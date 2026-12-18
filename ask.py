
from helpdesk.pipeline import ask


if __name__ == "__main__":
    question = input("Enter your question: ")

    result = ask(question)

    print("\nAnswer:")
    print(result["answer"])

    if result.get("sources"):
        print("\nSources:")
        for source in result["sources"]:
            print(f"- {source['doc']}, Page {source['page']}")
