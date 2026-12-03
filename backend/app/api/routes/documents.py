from fastapi import APIRouter, File, HTTPException, UploadFile

from backend.app.models.responses import DocumentUploadResponse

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
            status_code = 415,
            detail="File must have supported extension: PDF, TXT, or MD."
        )

    extension = f".{file_extension[1]}"

    if extension not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=415,
            detail="Unsupported file type. Only PDF, TXT, or MD files are allowed."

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

    return DocumentUploadResponse(
        filename=filename,
        content_type=file.content_type,
        size_bytes=len(contents),
        message="Document uploaded and validated successfully."
    )