
import json
import sys
from pathlib import Path

# Make the project root available for imports.
PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from helpdesk.pipeline import ask


TEST_SET_PATH = PROJECT_ROOT / "eval" / "test_set.json"


def check_answer(question, result):
    """Check whether the answer contains all required keyword groups."""
    if question["kind"] == "decline":
        return result.get("dont_know") is True

    answer = result.get("answer", "").lower()
    answer = answer.replace(",", "")
    for alternatives in question.get("must_include", []):
        if not any(keyword.lower() in answer for keyword in alternatives):
            return False

    return True


def normalize_sources(sources):
    """Convert source citations into comparable document-page pairs."""
    normalized = set()

    for source in sources:
        document = source.get("doc", "")
        page = source.get("page", "")

        if isinstance(page, list):
            for page_number in page:
                normalized.add((document, str(page_number)))
        else:
            normalized.add((document, str(page)))

    return normalized


def check_sources(question, result):
    """Check whether the expected document citations are present."""
    expected = normalize_sources(question.get("sources", []))
    actual = normalize_sources(result.get("sources", []))

    return expected == actual


def check_refusal(question, result):
    """Check whether the system correctly handles supported and unsupported questions."""
    should_decline = question["kind"] == "decline"
    actually_declined = result.get("dont_know") is True

    return should_decline == actually_declined


def main():
    with open(TEST_SET_PATH, "r", encoding="utf-8") as file:
        test_questions = json.load(file)

    answer_score = 0
    citation_score = 0
    refusal_score = 0

    print("\nCAMPUS STUDENT HELP DESK - EVALUATION")
    print("=" * 65)

    for question in test_questions:
        question_id = question["id"]

        print(f"\nTesting {question_id}: {question['question']}")

        try:
            result = ask(question["question"])

            answer_ok = check_answer(question, result)
            citation_ok = check_sources(question, result)
            refusal_ok = check_refusal(question, result)

        except Exception as error:
            print(f"ERROR: {error}")
            answer_ok = False
            citation_ok = False
            refusal_ok = False

        answer_score += 3 if answer_ok else 0
        citation_score += 1 if citation_ok else 0
        refusal_score += 1 if refusal_ok else 0

        print(f"  Answer correctness: {'PASS' if answer_ok else 'FAIL'}")
        print(f"  Source citations:   {'PASS' if citation_ok else 'FAIL'}")
        print(f"  Refusal behaviour:  {'PASS' if refusal_ok else 'FAIL'}")

    total_score = answer_score + citation_score + refusal_score

    print("\n" + "=" * 65)
    print("FINAL EVALUATION RESULTS")
    print("=" * 65)
    print(f"Answer correctness: {answer_score}/30")
    print(f"Source citations:   {citation_score}/10")
    print(f"Refusal behaviour:  {refusal_score}/10")
    print("-" * 65)
    print(f"TOTAL SCORE:        {total_score}/50")
    print("=" * 65)


if __name__ == "__main__":
    main()
