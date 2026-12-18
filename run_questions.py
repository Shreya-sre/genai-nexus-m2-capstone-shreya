
import json
import sys
from pathlib import Path

from ask import ask


def main():
    if len(sys.argv) != 3:
        print(
            "Usage: python run_questions.py "
            "<questions.json> <results.json>"
        )
        return

    questions_file = Path(sys.argv[1])
    results_file = Path(sys.argv[2])

    with open(questions_file, "r", encoding="utf-8") as file:
        questions = json.load(file)

    results = []

    for index, question_data in enumerate(questions, start=1):
        question_id = question_data["id"]
        question_text = question_data["question"]

        print(f"\nProcessing {question_id}: {question_text}")

        try:
            response = ask(question_text)

            # Convert page numbers into integers for the evaluator.
            sources = []

            for source in response.get("sources", []):
                page_value = source.get("page")

                if isinstance(page_value, str) and page_value.isdigit():
                    page_value = int(page_value)

                sources.append({
                    "doc": source["doc"],
                    "page": page_value
                })

            result = {
                "id": question_id,
                "answer": response.get("answer", ""),
                "sources": sources,
                "dont_know": response.get("dont_know", False),
                "sql": None
            }

        except Exception as error:
            print(f"Error processing {question_id}: {error}")

            result = {
                "id": question_id,
                "answer": "I don't know.",
                "sources": [],
                "dont_know": True,
                "sql": None
            }

        results.append(result)

        print("Answer:", result["answer"])

    with open(results_file, "w", encoding="utf-8") as file:
        json.dump(results, file, indent=2, ensure_ascii=False)

    print(f"\nCompleted {len(results)} questions.")
    print(f"Results saved to: {results_file}")


if __name__ == "__main__":
    main()
