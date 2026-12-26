import re
from pathlib import Path
from pypdf import PdfReader

from config.settings import DOCUMENTS_PATH

# Headings used to identify separate handbook sections
SECTION_HEADINGS = [
    "Harassment and violence",
    "Workplace harassment",
    "Workplace violence",
    "Supporting victims",
    "Get help early on",
    "Representing our company through social media",
    "Attendance",
    "Workplace policies",
    "Confidentiality and data protection",
    "Parental leave",
    "Paternity and maternity leave",
    "Returning to work after parental leave",
]

def is_table_of_contents(text: str) -> bool:
    """Detect pages that mainly contain table-of-contents entries."""

    lines = [line.strip() for line in text.splitlines() if line.strip()]

    if len(lines) < 5:
        return False

    numbered_lines = sum(
        bool(re.search(r"\s+\d{1,3}$", line))
        for line in lines
    )

    return numbered_lines / len(lines) >= 0.4

def load_pdf_documents():
    """Read all PDF files and extract text page by page."""

    documents = []

    pdf_files = list(DOCUMENTS_PATH.glob("*.pdf"))

    if not pdf_files:
        print("No PDF files found in the documents folder.")
        return documents

    for pdf_file in pdf_files:
        reader = PdfReader(str(pdf_file))

        for page_number, page in enumerate(reader.pages, start=1):
            text = page.extract_text() or ""

            if text.strip() and not is_table_of_contents(text):
                documents.append({
                    "text": text,
                    "source": pdf_file.name,
                    "page": page_number
                })

    return documents




def split_into_chunks(documents, chunk_size=1000, overlap=200):
    """Split PDF pages into section-aware overlapping chunks."""

    chunks = []
    current_heading = "General"
    current_source = None

    for document in documents:

        # Reset section heading when a new PDF starts
        if document["source"] != current_source:
            current_source = document["source"]
            current_heading = "General"

        text = document["text"]

        lines = [
            line.strip()
            for line in text.splitlines()
            if line.strip()
        ]

        sections = []
        current_lines = []

        for line in lines:

            if line in SECTION_HEADINGS:

                # Save the previous section
                if current_lines:
                    sections.append({
                        "heading": current_heading,
                        "text": "\n".join(current_lines)
                    })

                # Start a new section
                current_heading = line
                current_lines = []

            else:
                current_lines.append(line)

        # Save the final section
        if current_lines:
            sections.append({
                "heading": current_heading,
                "text": "\n".join(current_lines)
            })

        # Split each section into smaller chunks
        for section in sections:

            paragraphs = [
                paragraph.strip()
                for paragraph in section["text"].split("\n")
                if paragraph.strip()
            ]

            current_chunk = []
            current_length = 0

            for paragraph in paragraphs:

                if (
                    current_length + len(paragraph) > chunk_size
                    and current_chunk
                ):
                    chunks.append({
                        "text": "\n".join(current_chunk),
                        "source": document["source"],
                        "page": document["page"],
                        "section": section["heading"]
                    })

                    # Preserve recent paragraphs for overlap
                    overlap_paragraphs = []
                    overlap_length = 0

                    for previous in reversed(current_chunk):
                        if overlap_length + len(previous) > overlap:
                            break

                        overlap_paragraphs.insert(0, previous)
                        overlap_length += len(previous)

                    current_chunk = overlap_paragraphs
                    current_length = overlap_length

                current_chunk.append(paragraph)
                current_length += len(paragraph)

            if current_chunk:
                chunks.append({
                    "text": "\n".join(current_chunk),
                    "source": document["source"],
                    "page": document["page"],
                    "section": section["heading"]
                })

    return chunks





if __name__ == "__main__":
    documents = load_pdf_documents()
    chunks = split_into_chunks(documents)

    print(f"PDF pages extracted: {len(documents)}")
    print(f"Text chunks created: {len(chunks)}")

    for chunk in chunks:
        if chunk["page"] in [6, 7, 8]:
            print(f"\nPAGE: {chunk['page']}")
            print(f"SECTION: {chunk['section']}")
            print(chunk["text"][:700])
            print("=" * 60)
