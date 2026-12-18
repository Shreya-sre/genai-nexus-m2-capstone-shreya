
import argparse
import json

from helpdesk.pipeline import ask


def display_answer(question):
    """Ask the help desk and display the complete response."""

    result = ask(question)

    print("\nCAMPUS STUDENT HELP DESK")
    print("=" * 45)

    print(json.dumps(result, indent=4, ensure_ascii=False))

    print("=" * 45)


def main():
    parser = argparse.ArgumentParser(
        description="Campus Student Help Desk"
    )

    parser.add_argument(
        "question",
        nargs="*",
        help="Enter a question inside quotation marks."
    )

    parser.add_argument(
        "-i",
        "--interactive",
        action="store_true",
        help="Start interactive question mode."
    )

    args = parser.parse_args()

    if args.question and args.interactive:
        parser.error(
            "Enter a question or use --interactive, not both."
        )

    if args.question:
        question = " ".join(args.question)
        display_answer(question)

    else:
        print("CAMPUS STUDENT HELP DESK")
        print("Enter your question. Press Ctrl+C to exit.")

        while True:
            try:
                question = input("\nEnter your question: ").strip()

                if not question:
                    print("Please enter a question.")
                    continue

                display_answer(question)

            except KeyboardInterrupt:
                print("\nExiting Campus Student Help Desk.")
                break


if __name__ == "__main__":
    main()
