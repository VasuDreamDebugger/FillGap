import io
import re
import unicodedata
from typing import BinaryIO
import pdfplumber
from docx import Document
from fastapi import HTTPException, status

MAX_FILE_SIZE = 5 * 1024 * 1024  # 5MB

def clean_text(text: str) -> str:
    """
    Remove control characters, normalize whitespace, and clean text.
    """
    if not text:
        return ""
    
    # Remove control characters
    text = "".join(ch for ch in text if unicodedata.category(ch)[0] != "C" or ch in "\n\r\t")
    
    # Normalize whitespaces: replace multiple spaces/tabs/newlines with a single space
    text = re.sub(r'\s+', ' ', text)
    
    return text.strip()

async def parse_pdf(file_bytes: bytes) -> str:
    """
    Extract text from PDF using pdfplumber.
    """
    text = ""
    try:
        with pdfplumber.open(io.BytesIO(file_bytes)) as pdf:
            for page in pdf.pages:
                page_text = page.extract_text()
                if page_text:
                    text += page_text + "\n"
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=f"Error parsing PDF: {str(e)}"
        )
    return clean_text(text)

async def parse_docx(file_bytes: bytes) -> str:
    """
    Extract text from DOCX using python-docx.
    """
    text = ""
    try:
        doc = Document(io.BytesIO(file_bytes))
        for para in doc.paragraphs:
            text += para.text + "\n"
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=f"Error parsing DOCX: {str(e)}"
        )
    return clean_text(text)

async def get_parsed_text(file_bytes: bytes, filename: str) -> str:
    """
    Validate file type/size and delegate to appropriate parser.
    """
    if len(file_bytes) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail="File size exceeds the 5MB limit"
        )

    extension = filename.split(".")[-1].lower()
    
    if extension == "pdf":
        return await parse_pdf(file_bytes)
    elif extension == "docx":
        return await parse_docx(file_bytes)
    else:
        raise HTTPException(
            status_code=status.HTTP_415_UNSUPPORTED_MEDIA_TYPE,
            detail="Unsupported file type. Please upload a PDF or DOCX file."
        )
