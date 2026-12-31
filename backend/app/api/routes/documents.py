
import logging
from uuid import UUID

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from backend.app.database.connection import get_db
from backend.app.database.models import Document, DocumentChunkRecord
from backend.app.services.chunking import chunk_document

from backend.app.models.responses import DocumentUploadResponse
from backend.app.services.ingestion import (
    extract_document,
    DocumentExtractionError
)
from backend.app.services.storage import (
    save_uploaded_file,
    delete_uploaded_file
)


logger = logging.getLogger(__name__)

router = APIRouter(
    prefix="/api/v1/documents",
    tags=["Documents"]
)

ALLOWED_EXTENSIONS = {".pdf", ".txt", ".md"}
MAX_FILE_SIZE = 10 * 1024 * 1024  # 10 MB


@router.post("/upload", response_model=DocumentUploadResponse)
async def upload_document(
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    filename = file.filename or ""
    file_extension = filename.lower().rsplit(".", 1)

    if len(file_extension) != 2:
        raise HTTPException(
            status_code=415,
            detail="File must have a supported extension: PDF, TXT, or MD."
        )

    extension = f".{file_extension[1]}"

    if extension not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=415,
            detail="Unsupported file type. Only PDF, TXT, and MD files are allowed."
        )

    contents = await file.read(MAX_FILE_SIZE + 1)

    if not contents:
        raise HTTPException(
            status_code=400,
            detail="Uploaded file is empty."
        )

    if len(contents) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=413,
            detail="File exceeds the maximum allowed size of 10 MB."
        )

    try:
        extracted_pages = extract_document(contents, filename)

    except DocumentExtractionError as error:
        raise HTTPException(
            status_code=422,
            detail=str(error)
        ) from error

    total_characters = sum(
        len(page["text"]) for page in extracted_pages
    )

    chunks = chunk_document(extracted_pages)
    logger.info(
        "Generated %s chunks for document: %s",
        len(chunks),
        filename
    )

    document_id, storage_path = save_uploaded_file(
        contents,
        filename
    )

    document = Document(
        id=UUID(document_id),
        filename=filename,
        content_type=file.content_type,
        size_bytes=len(contents),
        storage_path=storage_path
    )

    chunk_records = [
        DocumentChunkRecord(
            document_id=UUID(document_id),
            chunk_index=chunk["chunk_index"],
            page_number=chunk["page_number"],
            content=chunk["text"]
        )
        for chunk in chunks
    ]

    try:
        db.add(document)
        db.add_all(chunk_records)
        db.commit()

        logger.info(
            "Saved document '%s' and %s chunks to PostgreSQL.",
            filename,
            len(chunk_records)
        )

    except SQLAlchemyError as error:
        db.rollback()

        try:
            delete_uploaded_file(storage_path)
        except (OSError, ValueError):
            logger.exception(
                "Failed to clean up uploaded file: %s",
                storage_path
            )

        logger.exception(
            "Failed to save document and its chunks."
        )

        raise HTTPException(
            status_code=500,
            detail="Document and its chunks could not be saved."
        ) from error

    return DocumentUploadResponse(
        document_id=document_id,
        filename=filename,
        content_type=file.content_type,
        size_bytes=len(contents),
        message=(
            f"Document uploaded and text extracted successfully. "
            f"Extracted {len(extracted_pages)} page(s) "
            f"with {total_characters} characters. "
            f"Saved {len(chunk_records)} text chunks to PostgreSQL."
        )
    )
