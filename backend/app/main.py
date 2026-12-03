
from fastapi import FastAPI
from backend.app.api.routes.documents import router as documents_router

from backend.app.models.responses import (
    RootResponse,
    HealthResponse
)

app = FastAPI(
    title="DevDocs AI",
    description="A RAG-powered developer knowledge assistant",
    version="0.1.0"
)

app.include_router(documents_router)


@app.get("/", response_model=RootResponse)
async def root():
    return RootResponse(
        message="Welcome to DevDocs AI",
        status="running"
    )


@app.get("/health", response_model=HealthResponse)
async def health_check():
    return {
        "status": "healthy",
        "service": "devdocs-ai"
    }
