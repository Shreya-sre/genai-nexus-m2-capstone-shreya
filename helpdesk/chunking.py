
import re
import json
from pathlib import Path


def is_section_heading(text):
    """Identify main numbered section headings."""
    return bool(re.match(r"^\s*\d+\.\s+\S", text))


def group_records_into_chunks(records):
    """
    Group extracted records into meaningful chunks.
    Academic regulation clauses are stored separately.
    Tables remain complete chunks.
    """

    chunks = []

    if not records:
        return chunks

    document_name = records[0]["metadata"]["document"]
    is_circular = document_name.startswith("circular_")
    is_academic_regulation = (
        document_name == "nfit_academic_regulations_r2024.pdf"
    )

    current_text = []
    current_metadata = None
    current_section = "Introduction"
    circular_stage = "header"

    def save_chunk():
        nonlocal current_text, current_metadata

        if current_text:
            chunks.append({
                "text": "\n\n".join(current_text),
                "metadata": current_metadata.copy()
            })
            current_text = []
            current_metadata = None

    def start_chunk(metadata, section, content_type="text", clause_id=None):
        nonlocal current_metadata, current_section

        current_section = section
        current_metadata = {
            **metadata,
            "section": section,
            "content_type": content_type
        }

        if clause_id:
            current_metadata["clause_id"] = clause_id

    for record in records:

        text = record["text"].strip()
        record_type = record["type"]
        metadata = record["metadata"]

        if not text:
            continue

        # Preserve complete tables.
        if record_type == "table":
            save_chunk()
            chunks.append({
                "text": text,
                "metadata": {
                    **metadata,
                    "section": current_section,
                    "content_type": "table"
                }
            })
            continue

        # Academic regulations: one numbered clause per chunk.
        if is_academic_regulation:

            clause_match = re.match(
                r"^\s*(\d+\.\d+)\s+(.+)$",
                text,
                re.DOTALL
            )

            if clause_match:
                save_chunk()

                clause_id = clause_match.group(1)
                clause_text = text

                start_chunk(
                    metadata,
                    f"Clause {clause_id}",
                    clause_id=clause_id
                )
                current_text.append(clause_text)
                save_chunk()
                continue

            # Main section headings.
            if record_type == "heading":
                save_chunk()
                current_section = text
                continue

            # Keep unnumbered introductory text separately.
            save_chunk()
            start_chunk(metadata, current_section)
            current_text.append(text)
            save_chunk()
            continue

        # Circular document processing.
        if is_circular:

            if record_type == "heading":
                if text.startswith("Circular No."):
                    if not current_text:
                        start_chunk(metadata, "Circular Details")
                    current_text.append(text)
                continue

            if text in [
                "Dean (Academics)",
                "Controller of Examinations",
                "Northfield Institute of Technology"
            ]:
                save_chunk()
                continue

            if circular_stage == "header":

                if text.startswith("The "):
                    save_chunk()
                    circular_stage = "rules"
                    start_chunk(metadata, "Introduction")
                    current_text.append(text)
                else:
                    if not current_text:
                        start_chunk(metadata, "Circular Details")
                    current_text.append(text)

                continue

            save_chunk()

            if text.startswith("Clauses "):
                section = "Unchanged Clauses"
            else:
                section = text.split("(")[0].strip().rstrip(".")

            start_chunk(metadata, section)
            current_text.append(text)
            continue

        # Fee policy and other documents.
        if is_section_heading(text):
            save_chunk()
            current_section = text

        if not current_text:
            start_chunk(metadata, current_section)

        current_text.append(text)

    save_chunk()

    # Document-level metadata.
    document_metadata = {
        "circular_AC-07-2026_attendance.pdf": {
            "document_type": "circular",
            "document_date": "2026-06-02",
            "effective_date": "2026-07-20",
            "overrides": [
                "clause 3.1",
                "clause 3.3",
                "clause 3.5 (first sentence)"
            ]
        },
        "circular_EX-03-2026_examinations.pdf": {
            "document_type": "circular",
            "document_date": "2026-11-10",
            "overrides": ["clause 7.2", "clause 7.3"]
        },
        "nfit_academic_regulations_r2024.pdf": {
            "document_type": "regulation",
            "document_date": "2024-05-14",
            "overrides": []
        },
        "nfit_fee_and_refund_policy_2026-27.pdf": {
            "document_type": "fee_policy",
            "document_date": "2026-04-01",
            "overrides": []
        }
    }

    for chunk in chunks:
        document = chunk["metadata"]["document"]
        chunk["metadata"].update(document_metadata[document])

    for number, chunk in enumerate(chunks, start=1):
        chunk["chunk_id"] = f"chunk_{number:03d}"

    return chunks


def load_extracted_records(json_path):
    """Load extracted PDF records from JSON."""
    with open(json_path, "r", encoding="utf-8") as file:
        return json.load(file)


if __name__ == "__main__":

    project_root = Path(__file__).resolve().parent.parent

    json_path = (
        project_root
        / "data"
        / "campus_capstone_pack"
        / "processed"
        / "nfit_academic_regulations_r2024.json"
    )

    records = load_extracted_records(json_path)
    chunks = group_records_into_chunks(records)

    print("Total records:", len(records))
    print("Total chunks:", len(chunks))

    for chunk in chunks:
        print("\n" + "=" * 60)
        print("Chunk ID:", chunk["chunk_id"])
        print("Section:", chunk["metadata"]["section"])
        print("Clause ID:", chunk["metadata"].get("clause_id"))
        print("Page:", chunk["metadata"]["page"])
        print("Text:", chunk["text"])
