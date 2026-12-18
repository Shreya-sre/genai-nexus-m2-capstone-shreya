
import json
import re
from pathlib import Path

from docling.document_converter import DocumentConverter


def extract_pdf(pdf_path, output_dir):
    """
    Extract PDF content into page-aware structured JSON
    and readable Markdown.
    """

    print(f"\nReading PDF: {pdf_path.name}")

    converter = DocumentConverter()
    result = converter.convert(str(pdf_path))
    document = result.document

    records = []
    current_section = "Introduction"

    for item, level in document.iterate_items():

        item_type = type(item).__name__

        # Identify the type of document element
        if item_type == "TableItem":
            content = item.export_to_markdown(document)
            element_type = "table"


        
        elif hasattr(item, "text") and item.text.strip():
            content = item.text.strip()

            # Preserve original numbered clause markers from Docling.
            if item_type == "ListItem" and getattr(item, "enumerated", False):
                marker = getattr(item, "marker", None)

                if marker and re.fullmatch(r"\d+\.\d+", str(marker)):
                    content = f"{marker} {content}"

            if item_type == "SectionHeaderItem":
                current_section = content
                element_type = "heading"
            else:
                element_type = "text"
    

        else:
            continue

        # Get the original PDF page number
        page_numbers = sorted({
            provenance.page_no
            for provenance in getattr(item, "prov", [])
            if getattr(provenance, "page_no", None) is not None
        })

        # Store the extracted element and its metadata
        records.append({
            "text": content,
            "type": element_type,
            "metadata": {
                "document": pdf_path.name,
                "page": page_numbers,
                "section": current_section
            }
        })

    # Create the output directory
    output_dir.mkdir(parents=True, exist_ok=True)

    # Save structured JSON
    json_path = output_dir / f"{pdf_path.stem}.json"

    json_path.write_text(
        json.dumps(records, indent=4, ensure_ascii=False),
        encoding="utf-8"
    )

    # Save readable Markdown
    markdown_content = "\n\n".join(
        record["text"] for record in records
    )

    markdown_path = output_dir / f"{pdf_path.stem}.md"

    markdown_path.write_text(
        markdown_content,
        encoding="utf-8"
    )

    print(f"Extracted elements: {len(records)}")
    print(f"JSON saved to: {json_path}")
    print(f"Markdown saved to: {markdown_path}")

    return records


if __name__ == "__main__":

    project_root = Path(__file__).resolve().parent.parent

    documents_dir = (
        project_root
        / "data"
        / "campus_capstone_pack"
        / "documents"
    )

    output_dir = (
        project_root
        / "data"
        / "campus_capstone_pack"
        / "processed"
    )

    pdf_files = sorted(documents_dir.glob("*.pdf"))

    if not pdf_files:
        raise FileNotFoundError("No PDF documents found!")

    for pdf_path in pdf_files:
        extract_pdf(pdf_path, output_dir)

    print("\nAll PDF documents processed!")
