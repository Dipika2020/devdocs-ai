
from typing import TypedDict


class DocumentChunk(TypedDict):
    """
    Represents an individual chunk of extracted document text.
    """

    chunk_index: int
    page_number: int | None
    text: str


def chunk_text(
    text: str,
    chunk_size: int = 500,
    chunk_overlap: int = 100
) -> list[str]:
    """
    Split text into smaller chunks with overlapping content.

    Args:
        text: The extracted document text.
        chunk_size: Maximum number of characters per chunk.
        chunk_overlap: Number of characters shared between chunks.

    Returns:
        A list of text chunks.
    """

    if chunk_size <= 0:
        raise ValueError("chunk_size must be greater than zero.")

    if chunk_overlap < 0:
        raise ValueError("chunk_overlap cannot be negative.")

    if chunk_overlap >= chunk_size:
        raise ValueError(
            "chunk_overlap must be smaller than chunk_size."
        )

    text = text.strip()

    if not text:
        return []

    chunks = []
    start = 0

    while start < len(text):
        end = start + chunk_size

        chunk = text[start:end].strip()

        if chunk:
            chunks.append(chunk)

        if end >= len(text):
            break

        start = end - chunk_overlap

    return chunks


def chunk_document(
    extracted_pages: list[dict],
    chunk_size: int = 500,
    chunk_overlap: int = 100
) -> list[DocumentChunk]:
    """
    Split extracted document pages into chunks while preserving
    their original page numbers.
    """

    chunks: list[DocumentChunk] = []

    for page in extracted_pages:
        page_chunks = chunk_text(
            text=page["text"],
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap
        )

        for chunk in page_chunks:
            chunks.append({
                "chunk_index": len(chunks),
                "page_number": page["page_number"],
                "text": chunk
            })

    return chunks
