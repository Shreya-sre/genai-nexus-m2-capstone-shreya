import re
import json
from pathlib import Path

def is_section_heading(text):
    """
    Identify numbered section headings.
    Example: 1. Definitions, 3. Attendance
    """

    pattern = r"^\s*\d+\.\s+\S"

    return bool(re.match(pattern, text))



def group_records_into_chunks(records):
    """
    Group extracted records into meaningful document chunks.
    Circular details and rules are handled separately.
    Tables are always preserved as complete chunks.
    """

    chunks = []

    if not records:
        return chunks

    document_name = records[0]["metadata"]["document"]
    is_circular = document_name.startswith("circular_")

    current_text = []
    current_metadata = None
    current_section = "Introduction"

    # Tracks whether we are reading circular details or rules.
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

    def start_chunk(metadata, section, content_type="text"):
        nonlocal current_metadata, current_section

        current_section = section
        current_metadata = {
            **metadata,
            "section": section,
            "content_type": content_type
        }

    for record in records:

        text = record["text"].strip()
        record_type = record["type"]
        metadata = record["metadata"]

        if not text:
            continue

        # Preserve each complete table as a separate chunk.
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

        # ---------------------------------
        # Circular document processing
        # ---------------------------------
        if is_circular:

            # Keep the circular number in the details chunk.
            # Ignore the institute title heading.
            if record_type == "heading":
                if text.startswith("Circular No."):
                    if not current_text:
                        start_chunk(metadata, "Circular Details")

                    current_text.append(text)

                continue

            # Ignore signatures and repeated institute footer.
            if text in [
                "Dean (Academics)",
                "Controller of Examinations",
                "Northfield Institute of Technology"
            ]:
                save_chunk()
                continue

            # Stage 1: Collect circular details.
            if circular_stage == "header":

                # The main introduction begins with "The ...".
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

            # Stage 2: Each rule gets its own chunk.
            save_chunk()

            if text.startswith("Clauses "):
                section = "Unchanged Clauses"
            else:
                section = text.split("(")[0].strip().rstrip(".")

            start_chunk(metadata, section)
            current_text.append(text)

            continue

        # ---------------------------------
        # Regulations and fee policy
        # ---------------------------------

        if is_section_heading(text):
            save_chunk()
            current_section = text

        if not current_text:
            start_chunk(metadata, current_section)

        current_text.append(text)

    # Save the final remaining chunk.
    save_chunk()

  
    
    # Add document-level metadata to every chunk.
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
            "overrides": [
                "clause 7.2",
                "clause 7.3"
            ]
        }    ,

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

    # Attach the appropriate metadata to each chunk.
    for chunk in chunks:
        document = chunk["metadata"]["document"]        

        chunk["metadata"].update(document_metadata[document])

    # Assign unique chunk IDs.
    for number, chunk in enumerate(chunks, start=1):
        chunk["chunk_id"] = f"chunk_{number:03d}"

    return chunks

   


def load_extracted_records(json_path):
    """
    Load extracted PDF records from a JSON file.
    """

    with open(json_path, "r", encoding="utf-8") as file:
        records = json.load(file)

    return records


if __name__ == "__main__":

    project_root = Path(__file__).resolve().parent.parent

    json_path = (
        project_root
        / "data"
        / "campus_capstone_pack"
        / "processed"
        / "nfit_fee_and_refund_policy_2026-27.json"
    )

    records = load_extracted_records(json_path)

    chunks = group_records_into_chunks(records)

    print("Total records:", len(records))
    print("Total chunks:", len(chunks))

    for chunk in chunks:
        print("\n" + "=" * 60)
        print("Chunk ID:", chunk["chunk_id"])
        print("Section:", chunk["metadata"]["section"])
        print("Content type:", chunk["metadata"]["content_type"])
        print("Metadata:", chunk["metadata"])
        if chunk["metadata"]["content_type"] == "table":
            print("Complete table:\n", chunk["text"])
        else:
            print("Text:", chunk["text"][:300])
        print("Page:", chunk["metadata"]["page"])
