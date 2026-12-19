
from pathlib import Path
import json
import re
import chromadb


def search_documents(question, top_k=10):
    project_root = Path(__file__).resolve().parent.parent
    database_dir = project_root / "vector_db"

    client = chromadb.PersistentClient(path=str(database_dir))
    collection = client.get_collection(name="campus_helpdesk")

    retrieved_chunks = []
    seen_ids = set()

    def add_chunks(ids, documents, metadatas, distances=None):
        for i, chunk_id in enumerate(ids):
            if chunk_id in seen_ids:
                continue

            seen_ids.add(chunk_id)

            retrieved_chunks.append({
                "text": documents[i],
                "metadata": metadatas[i],
                "distance": distances[i] if distances else None
            })

    # Step 1: Check whether the question mentions a clause number.
    clause_match = re.search(
        r"\b(?:clause\s*)?(\d{1,2}\.\d{1,2})\b",
        question,
        re.IGNORECASE
    )

    if clause_match:
        clause_id = clause_match.group(1)

        # Step 2: Retrieve the exact clause.
        exact_result = collection.get(
            where={"clause_id": clause_id},
            include=["documents", "metadatas"]
        )

        add_chunks(
            exact_result["ids"],
            exact_result["documents"],
            exact_result["metadatas"]
        )

        # Step 3: Find newer circulars that override this clause.
        circulars = collection.get(
            where={"document_type": "circular"},
            include=["documents", "metadatas"]
        )

        for i, metadata in enumerate(circulars["metadatas"]):
            overrides = metadata.get("overrides", "[]")

            try:
                overrides = json.loads(overrides)
            except (TypeError, json.JSONDecodeError):
                overrides = []

            override_clause_ids = []

            for item in overrides:
                match = re.search(r"\b(\d{1,2}\.\d{1,2})\b", str(item))

                if match:
                    override_clause_ids.append(match.group(1))

            if clause_id in override_clause_ids:
                add_chunks(
                    [circulars["ids"][i]],
                    [circulars["documents"][i]],
                    [metadata]
                )
               

    # Step 4: Also perform normal semantic retrieval.
    semantic_results = collection.query(
        query_texts=[question],
        n_results=top_k
    )

    add_chunks(
        semantic_results["ids"][0],
        semantic_results["documents"][0],
        semantic_results["metadatas"][0],
        semantic_results["distances"][0]
    )

    return retrieved_chunks
