
import httpx

from backend.app.config import settings


def _generate_embeddings(
    texts: list[str],
    task_prefix: str,
) -> list[list[float]]:
    """
    Generate embeddings for a list of texts using Ollama.

    Args:
        texts: Texts to convert into embedding vectors.
        task_prefix: Nomic task prefix for documents or queries.

    Returns:
        A list of embedding vectors.
    """
    if not texts:
        return []

    if any(not text.strip() for text in texts):
        raise ValueError("Input texts must not be empty.")

    prefixed_texts = [
        f"{task_prefix}: {text}"
        for text in texts
    ]

    payload = {
        "model": settings.embedding_model,
        "input": prefixed_texts,
    }

    try:
        response = httpx.post(
            f"{settings.ollama_base_url}/api/embed",
            json=payload,
            timeout=120.0,
        )
        response.raise_for_status()

    except httpx.HTTPError as error:
        raise RuntimeError(
            f"Could not generate embeddings using Ollama: {error}"
        ) from error

    embeddings = response.json()["embeddings"]

    if len(embeddings) != len(texts):
        raise RuntimeError(
            "Ollama returned an unexpected number of embeddings."
        )

    for embedding in embeddings:
        if len(embedding) != settings.embedding_dimensions:
            raise RuntimeError(
                f"Expected {settings.embedding_dimensions} dimensions, "
                f"but received {len(embedding)}."
            )

    return embeddings


def embed_documents(texts: list[str]) -> list[list[float]]:
    """
    Generate embeddings for document chunks.
    """
    return _generate_embeddings(
        texts=texts,
        task_prefix="search_document",
    )


def embed_query(query: str) -> list[float]:
    """
    Generate an embedding for a search query.
    """
    embeddings = _generate_embeddings(
        texts=[query],
        task_prefix="search_query",
    )

    return embeddings[0]
