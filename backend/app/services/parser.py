import os
import pymupdf


def extract_text_from_pdf(file_path: str) -> str:
    """
    Extract raw text from a PDF resume using PyMuPDF.
    """
    document = pymupdf.open(file_path)

    text = ""

    for page in document:
        text += page.get_text()

    document.close()

    return text


def extract_text_from_docx(file_path: str) -> str:
    """
    Extract raw text from a DOCX resume using python-docx.
    Extracts text from paragraphs and table cells.
    """
    try:
        import docx
    except ImportError:
        raise RuntimeError("python-docx is not installed. Please install python-docx to parse DOCX resumes.")

    doc = docx.Document(file_path)
    text_parts = []

    # Extract paragraphs
    for paragraph in doc.paragraphs:
        cleaned = paragraph.text.strip()
        if cleaned:
            text_parts.append(cleaned)

    # Extract tables (many resumes format skills/education in tables)
    for table in doc.tables:
        for row in table.rows:
            row_cells = [cell.text.strip() for cell in row.cells if cell.text.strip()]
            if row_cells:
                # Remove consecutive duplicate cell texts from merged cells
                deduped = []
                for cell_text in row_cells:
                    if not deduped or deduped[-1] != cell_text:
                        deduped.append(cell_text)
                if deduped:
                    text_parts.append(" | ".join(deduped))

    return "\n".join(text_parts)


def extract_text(file_path: str) -> str:
    """
    Unified entry point to extract text from PDF and DOCX files.
    """
    ext = os.path.splitext(file_path)[1].lower()

    if ext == ".pdf":
        return extract_text_from_pdf(file_path)
    elif ext == ".docx":
        return extract_text_from_docx(file_path)
    else:
        raise ValueError(f"Unsupported file format: {ext}. Only PDF and DOCX are supported.")
