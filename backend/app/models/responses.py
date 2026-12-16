from pydantic import BaseModel

class RootResponse(BaseModel):
    message: str
    status: str

class HealthResponse(BaseModel):
    status: str
    service: str

class DocumentUploadResponse(BaseModel):
    document_id: str
    filename: str
    content_type: str | None
    size_bytes: int
    message: str