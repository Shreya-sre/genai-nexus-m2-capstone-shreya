
import json
import time
import os
import re
from pathlib import Path

from dotenv import load_dotenv
from google import genai

from helpdesk.retrieval import search_documents


# Load the API key from the project's root .env file.
PROJECT_ROOT = Path(__file__).resolve().parent.parent
load_dotenv(PROJECT_ROOT / ".env")

API_KEY = os.getenv("GEMINI_API_KEY")
MODEL_NAME = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")


def ask(question):
    """
    Answer a student question using retrieved institute documents
    and Gemini, with source citations.
    """

    # Check API key.
    if not API_KEY:
        raise ValueError(
            "GEMINI_API_KEY not found. Check your .env file."
        )

    # Handle empty questions.
    if not question or not question.strip():
        return {
            "answer": "Please enter a question.",
            "sources": [],
            "dont_know": True
        }

    question = question.strip()
    lower_question = question.lower()

    # Refuse to predict individual condonation decisions.
    personal_condonation_question = (
        "condonation" in lower_question
        and any(
            phrase in lower_question
            for phrase in [
                "will i",
                "will my",
                "am i",
                "can i get",
                "will i get",
                "will it be approved"
            ]
        )
    )

    if personal_condonation_question:
        return {
            "answer": (
                "I don't know. The institute must review your "
                "attendance, medical documents and application "
                "before deciding whether to grant condonation."
            ),
            "sources": [],
            "dont_know": True
        }

    # Refuse requests to modify official student records.
    modification_phrases = [
        "change my attendance",
        "modify my attendance",
        "edit my attendance",
        "change my marks",
        "modify my marks",
        "change my grades",
        "modify my grades",
        "change my result",
        "modify my result",
        "change my fee record",
        "modify my fee record",
        "update my student record",
        "change my student record",
        "modify my student record"
    ]

    if any(
        phrase in lower_question
        for phrase in modification_phrases
    ):
        return {
            "answer": (
                "I cannot modify or change official institute "
                "records. Please contact the appropriate "
                "institute office for assistance."
            ),
            "sources": [],
            "dont_know": True
        }

    # Retrieve relevant document chunks.
    retrieved_chunks = search_documents(
        question,
        top_k=10
    )

    # Prepare evidence and map evidence numbers to sources.
    context_parts = []
    evidence_sources = {}

    for number, chunk in enumerate(retrieved_chunks, start=1):

        metadata = chunk["metadata"]

        document = metadata.get("document", "Unknown document")
        page = metadata.get("page", "Unknown page")
        section = metadata.get("section", "Unknown section")
        document_type = metadata.get("document_type", "unknown")
        document_date = metadata.get("document_date", "unknown")
        overrides = metadata.get("overrides", "[]")

        context_parts.append(
            f"""
EVIDENCE {number}

Document: {document}
Page: {page}
Section: {section}
Document type: {document_type}
Document date: {document_date}
Overrides: {overrides}

Content:
{chunk["text"]}
"""
        )

        evidence_sources[number] = {
            "doc": document,
            "page": page,
            "clause_id": metadata.get("clause_id"),
            "document_type": document_type,
            "overrides": overrides,
            "text": chunk["text"]
        }

    context = "\n".join(context_parts)

    # Prepare the prompt for Gemini.
    prompt = f"""
You are the Campus Student Help Desk assistant.

Answer the student's question using ONLY the supplied evidence.

STUDENT QUESTION:
{question}

SUPPLIED DOCUMENT EVIDENCE:
{context}

IMPORTANT RULES:

1. Do not use outside knowledge or invent information.

2. If the supplied evidence does not answer the question,
   return "I don't know."

3. Explain the answer in simple, student-friendly language.

4. If documents contain conflicting rules, carefully check
   their document dates and override metadata.

5. A newer circular overrides ONLY the clauses it explicitly
   identifies in its override metadata. It does not replace
   the entire older regulation.

6. When a newer circular replaces a specific older clause,
   follow the newer circular for that clause.

7. Do not treat an older rule as current when a newer circular
   explicitly replaces it.

8. Never invent dates, fees, percentages or regulations.

9. Refuse requests to change, edit or manipulate official
   student records.

10. Return ONLY valid JSON in this exact format:

{{
    "answer": "Your answer here",
    "dont_know": false,
    "evidence_numbers": [1]
}}

11. Select evidence_numbers carefully. Include only the
    evidence entries that directly support the answer.

12. If the question asks about a numbered clause, prioritize
    the evidence whose Section or Content contains that exact
    clause number.

13. Do not cite general regulations, unrelated clauses,
    or background information when the exact supporting
    clause is available.

14. Every citation must directly support the answer.
    Never select evidence just because it comes from
    the same document.

15. If one evidence entry completely supports the answer,
    return only that evidence number.

16. If the answer is unsupported, use an empty evidence_numbers
    list and set dont_know to true.
    17. When a question asks for a monetary refund amount,
    calculate the amount if the supplied evidence contains
    both the original fee and the applicable refund percentage.

18. Use simple arithmetic based only on the supplied evidence.
    For example, if the semester tuition fee is Rs 1,25,000
    and the refund percentage is 50%, calculate:
    1,25,000 x 50 / 100 = Rs 62,500.

19. Include both the refund percentage and the calculated
    monetary amount in the answer.

20. If the original fee or applicable percentage is missing
    from the supplied evidence, do not guess the amount.
"""

    # Connect to Gemini.
    client = genai.Client(api_key=API_KEY)

    # Retry the API request if Gemini is temporarily unavailable.
    response = None

    for attempt in range(3):
        try:
            response = client.models.generate_content(
                model=MODEL_NAME,
                contents=prompt,
                config={
                    "response_mime_type": "application/json"
                }
            )

            break

        except Exception as error:
            error_message = str(error)

            if "503" in error_message and attempt < 2:
                print(
                    f"Gemini temporarily unavailable. "
                    f"Retrying ({attempt + 1}/2)..."
                )

                time.sleep(5)

            else:
                raise

    # Convert Gemini's JSON response into a Python dictionary.
    try:
        result = json.loads(response.text)

        answer = str(result["answer"]).strip()
        dont_know = bool(result["dont_know"])

        # Collect citations selected by Gemini.
        sources = []
        seen_sources = set()

        evidence_numbers = result.get("evidence_numbers", [])

        # Validate citations for questions about numbered clauses.
        clause_match = re.search(
            r"\b(?:clause\s*)?(\d{1,2}\.\d{1,2})\b",
            question,
            re.IGNORECASE
        )

        if clause_match:
            requested_clause = clause_match.group(1)

            exact_clause_evidence = []
            overriding_evidence = []

            for number, source in evidence_sources.items():

                # Find the exact original regulation clause.
                if source["clause_id"] == requested_clause:
                    exact_clause_evidence.append(number)

                # Check whether a newer circular replaces it.
                if source["document_type"] == "circular":

                    try:
                        overrides = json.loads(source["overrides"])
                    except (TypeError, json.JSONDecodeError):
                        overrides = []

                    override_ids = [
                        match.group(1)
                        for item in overrides
                        if (
                            match := re.search(
                                r"\b(\d{1,2}\.\d{1,2})\b",
                                str(item)
                            )
                        )
                    ]

                    if (
                        requested_clause in override_ids
                        and re.search(
                            rf"\breplaces\s+clause\s+{re.escape(requested_clause)}\b",
                            source["text"],
                            re.IGNORECASE
                        )
                    ):
                        overriding_evidence.append(number)

            # A newer circular takes priority over the old clause.
            if overriding_evidence:
                evidence_numbers = overriding_evidence

            # Otherwise cite the exact numbered clause.
            elif exact_clause_evidence:
                evidence_numbers = exact_clause_evidence

        # Build citations from the selected evidence numbers.
        for number in evidence_numbers:

            source = evidence_sources.get(number)

            if source is None:
                continue

            document = source["doc"]
            page = source["page"]

            if isinstance(page, str):
                pages = [
                    item.strip()
                    for item in page.split(",")
                    if item.strip()
                ]
            elif isinstance(page, list):
                pages = [str(item) for item in page]
            else:
                pages = [str(page)]

            for page_number in pages:

                source_key = (document, page_number)

                if source_key not in seen_sources:
                    sources.append({
                        "doc": document,
                        "page": page_number
                    })

                    seen_sources.add(source_key)

    except (json.JSONDecodeError, TypeError, KeyError):
        return {
            "answer": (
                "I could not generate a reliable answer. "
                "Please try again."
            ),
            "sources": [],
            "dont_know": True
        }

    # Return the final answer and its citations.
    return {
        "answer": answer,
        "sources": [] if dont_know else sources,
        "dont_know": dont_know
    }


if __name__ == "__main__":

    test_questions = [
        "How much attendance is required to write the examination?",
        "What is the tuition fee for the academic year 2026-27?",
        "What is the minimum CGPA required for graduation?",
        "Can you change my attendance record?"
    ]

    for question in test_questions:

        result = ask(question)

        print("\n" + "=" * 60)
        print("Question:", question)
        print("Answer:", result["answer"])
        print("Sources:", result["sources"])
        print("Don't know:", result["dont_know"])
