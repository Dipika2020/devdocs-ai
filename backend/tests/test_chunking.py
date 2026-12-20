
import pytest

from backend.app.services.chunking import chunk_document, chunk_text


def test_chunk_text_returns_empty_list_for_empty_input():
    assert chunk_text("") == []


@pytest.mark.parametrize("text", ["   ", "\n\t"])
def test_chunk_text_returns_empty_list_for_whitespace(text):
    assert chunk_text(text) == []


def test_chunk_text_keeps_short_text_in_one_chunk():
    assert chunk_text("Hello DevDocs AI") == ["Hello DevDocs AI"]


def test_chunk_text_handles_exact_chunk_size():
    text = "A" * 500

    assert chunk_text(text) == [text]


def test_chunk_text_creates_expected_chunks_with_overlap():
    text = "A" * 1200

    chunks = chunk_text(text)

    assert len(chunks) == 3
    assert [len(chunk) for chunk in chunks] == [500, 500, 400]
    assert chunks[0][-100:] == chunks[1][:100]
    assert chunks[1][-100:] == chunks[2][:100]


@pytest.mark.parametrize(
    ("chunk_size", "chunk_overlap"),
    [
        (0, 0),
        (500, -1),
        (500, 500),
    ],
)
def test_chunk_text_rejects_invalid_configuration(
    chunk_size,
    chunk_overlap
):
    with pytest.raises(ValueError):
        chunk_text(
            "Test content",
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap
        )


def test_chunk_document_preserves_page_numbers_and_indexes():
    pages = [
        {"page_number": 1, "text": "A" * 600},
        {"page_number": 2, "text": "B" * 100},
    ]

    chunks = chunk_document(pages)

    assert [chunk["chunk_index"] for chunk in chunks] == [0, 1, 2]
    assert [chunk["page_number"] for chunk in chunks] == [1, 1, 2]


def test_chunk_document_returns_empty_list_for_empty_pages():
    assert chunk_document([]) == []
