
from backend.app.database.models import Document, DocumentChunkRecord


def test_document_model_uses_expected_table():
    assert Document.__tablename__ == "documents"


def test_document_chunk_model_uses_expected_table():
    assert DocumentChunkRecord.__tablename__ == "document_chunks"


def test_document_chunk_has_expected_columns():
    expected_columns = {
        "id",
        "document_id",
        "chunk_index",
        "page_number",
        "content",
        "created_at",
    }

    actual_columns = set(DocumentChunkRecord.__table__.columns.keys())

    assert actual_columns == expected_columns


def test_document_chunk_has_foreign_key():
    foreign_keys = DocumentChunkRecord.__table__.foreign_keys

    assert any(
        foreign_key.target_fullname == "documents.id"
        for foreign_key in foreign_keys
    )


def test_document_chunk_has_unique_constraint():
    constraints = DocumentChunkRecord.__table__.constraints

    assert any(
        constraint.name == "uq_document_chunk_index"
        for constraint in constraints
    )

