
from pathlib import Path
import chromadb


def search_documents(question, top_k=3):

    project_root = Path(__file__).resolve().parent.parent
    database_dir = project_root / "vector_db"

    client = chromadb.PersistentClient(
        path=str(database_dir)
    )

    collection = client.get_collection(
        name="campus_helpdesk"
    )

    results = collection.query(
        query_texts=[question],
        n_results=top_k
    )

    retrieved_chunks = []

    for i in range(len(results["ids"][0])):

        retrieved_chunks.append({
            "text": results["documents"][0][i],
            "metadata": results["metadatas"][0][i],
            "distance": results["distances"][0][i]
        })

    return retrieved_chunks


if __name__ == "__main__":

    question = "What is the tuition fee for the academic year 2026-27?"

    results = search_documents(question, top_k=10)

    print("\nQuestion:", question)
    print("\nRetrieved results:")

    for number, result in enumerate(results, start=1):

        print("\n" + "=" * 60)
        print("Result:", number)
        print("Document:", result["metadata"]["document"])
        print("Page:", result["metadata"]["page"])
        print("Section:", result["metadata"]["section"])
        print("Distance:", round(result["distance"], 4))
        print("Content:", result["text"])
