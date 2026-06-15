from pathlib import Path

from docx import Document
from fastapi import UploadFile
from pypdf import PdfReader

from app.utils.exceptions import BadRequestException

ALLOWED_RESUME_EXTENSIONS = {".pdf", ".docx"}


def validate_resume_extension(filename: str) -> str:
    extension = Path(filename).suffix.lower()
    if extension not in ALLOWED_RESUME_EXTENSIONS:
        raise BadRequestException("Only PDF and DOCX files are allowed")
    return extension


def extract_text_from_bytes(content: bytes, extension: str) -> str:
    if extension == ".pdf":
        return _extract_pdf(content)
    if extension == ".docx":
        return _extract_docx(content)
    raise BadRequestException("Unsupported file type")


def extract_text_from_path(file_path: str) -> str:
    extension = Path(file_path).suffix.lower()
    with open(file_path, "rb") as f:
        return extract_text_from_bytes(f.read(), extension)


async def read_upload_file(file: UploadFile) -> tuple[bytes, str]:
    if not file.filename:
        raise BadRequestException("No file provided")
    extension = validate_resume_extension(file.filename)
    content = await file.read()
    if not content:
        raise BadRequestException("Uploaded file is empty")
    return content, extension


def _extract_pdf(content: bytes) -> str:
    from io import BytesIO

    reader = PdfReader(BytesIO(content))
    pages = [page.extract_text() or "" for page in reader.pages]
    text = "\n".join(pages).strip()
    if not text:
        raise BadRequestException("Could not extract text from PDF. The file may be scanned or image-based.")
    return text


def _extract_docx(content: bytes) -> str:
    from io import BytesIO

    document = Document(BytesIO(content))
    paragraphs = [p.text for p in document.paragraphs if p.text.strip()]
    text = "\n".join(paragraphs).strip()
    if not text:
        raise BadRequestException("Could not extract text from DOCX. The document appears empty.")
    return text
