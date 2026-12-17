
import json
from pathlib import Path

import chromadb
from chromadb.utils.embedding_functions import DefaultEmbeddingFunction

from helpdesk.chunking import (
    load_extracted_records,
    group_records_into_chunks
)


def build_vector_store():
    """
    Load all extracted documents, create chunks,
    generate embeddings and store them in ChromaDB.
    """

    project_root = Path(__file__).resolve().parent.parent

    processed_dir = (
        project_root
        / "data"
        / "campus_capstone_pack"
        / "processed"
    )

    database_dir = project_root / "vector_db"

    # Find all four extracted JSON files.
    json_files = sorted(processed_dir.glob("*.json"))

    if not json_files:
        raise FileNotFoundError(
            "No extracted JSON files found!"
        )

    all_chunks = []

    # Process every document.
    for json_path in json_files:

        print(f"\nProcessing: {json_path.name}")

        records = load_extracted_records(json_path)

        chunks = group_records_into_chunks(records)

        # Give every chunk a globally unique ID.
        for chunk in chunks:
            document_name = chunk["metadata"]["document"]

            document_prefix = Path(document_name).stem

            chunk["chunk_id"] = (
                f"{document_prefix}_{chunk['chunk_id']}"
            )

        all_chunks.extend(chunks)

        print(f"Chunks created: {len(chunks)}")

    print(f"\nTotal chunks: {len(all_chunks)}")

    # Create persistent ChromaDB storage.
    client = chromadb.PersistentClient(
        path=str(database_dir)
    )

    collection_name = "campus_helpdesk"

    # Rebuild the collection cleanly if it already exists.
    existing_collections = [
        collection.name for collection in client.list_collections()
    ]

    if collection_name in existing_collections:
        client.delete_collection(name=collection_name)

    collection = client.create_collection(
        name=collection_name,
        embedding_function=DefaultEmbeddingFunction(),
        metadata={"hnsw:space": "cosine"}
    )

    ids = []
    documents = []
    metadatas = []

    for chunk in all_chunks:

        metadata = chunk["metadata"].copy()

        # ChromaDB metadata must contain simple values,
        # not Python lists or dictionaries.
        page_numbers = metadata.pop("page", [])

        metadata["page"] = ", ".join(
            str(page) for page in page_numbers
        )

        metadata["overrides"] = json.dumps(
            metadata.get("overrides", [])
        )

        ids.append(chunk["chunk_id"])
        documents.append(chunk["text"])
        metadatas.append(metadata)

    # ChromaDB automatically generates embeddings.
    collection.add(
        ids=ids,
        documents=documents,
        metadatas=metadatas
    )

    print("\nVector database created successfully!")
    print("Stored chunks:", collection.count())
    print("Database location:", database_dir)

    return collection


if __name__ == "__main__":
    build_vector_store()
