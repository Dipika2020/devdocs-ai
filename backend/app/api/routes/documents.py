from fastapi import APIRouter, File, HTTPException, UploadFile
from backend.app.services.storage import save_uploaded_file

from backend.app.models.responses import DocumentUploadResponse

from backend.app.services.ingestion import (
    extract_document,
    DocumentExtractionError
)

router = APIRouter(
    prefix="/api/v1/documents",
    tags=["Documents"]
)

ALLOWED_EXTENSIONS = {".pdf", ".txt", ".md"}
MAX_FILE_SIZE = 10 * 1024 * 1024  # 10 MB


@router.post("/upload", response_model=DocumentUploadResponse)
async def upload_document(file: UploadFile = File(...)):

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

    document_id, storage_path = save_uploaded_file(
        contents,
        filename
    )

    return DocumentUploadResponse(
        document_id=document_id,
        filename=filename,
        content_type=file.content_type,
        size_bytes=len(contents),
        message=(
            f"Document uploaded and text extracted successfully. "
            f"Extracted {len(extracted_pages)} page(s) "
            f"with {total_characters} characters."
        )
    )
