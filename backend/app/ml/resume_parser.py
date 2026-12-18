from io import BytesIO
from pathlib import Path
from zipfile import ZipFile
from pypdf import PdfReader
from docx import Document
MAX_FILE_SIZE = 5 * 1024 * 1024
MAX_TEXT_LENGTH = 100000
MAX_PAGES = 30
def extract_resume_text(filename: str, content: bytes) -> str:
    if not content:
        raise ValueError("The uploaded file is empty.")
    if len(content) > MAX_FILE_SIZE:
        raise ValueError("Maximum file size is 5 MB.")
    extension = Path(filename).suffix.lower()
    if extension == ".pdf":
        reader = PdfReader(BytesIO(content))
        if reader.is_encrypted:
            raise ValueError("Password-protected PDFs are not supported.")
        if len(reader.pages) > MAX_PAGES:
            raise ValueError("PDF must contain at most 30 pages.")
        text = "\n".join(
            page.extract_text() or ""
            for page in reader.pages
        )
    elif extension == ".docx":
        with ZipFile(BytesIO(content)) as archive:
            expanded_size = sum(
                item.file_size
                for item in archive.infolist()
            )
            if expanded_size > 30 * 1024 * 1024:
                raise ValueError("Word document is too large.")
        document = Document(BytesIO(content))
        paragraphs = [
            paragraph.text
            for paragraph in document.paragraphs
        ]
        for table in document.tables:
            for row in table.rows:
                for cell in row.cells:
                    paragraphs.append(cell.text)
        text = "\n".join(paragraphs)
    elif extension == ".txt":
        text = content.decode("utf-8-sig", errors="replace")
    else:
        raise ValueError(
            "Only PDF, DOCX and TXT files are supported."
        )
    text = text.strip()
    if len(text) < 20:
        raise ValueError(
            "No readable resume text found. "
            "Scanned PDF resumes are not yet supported."
        )
    if len(text) > MAX_TEXT_LENGTH:
        raise ValueError("Resume contains too much text.")
    return text
