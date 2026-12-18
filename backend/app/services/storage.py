
from pathlib import Path
from uuid import uuid4


# Project root: devdocs-ai/
PROJECT_ROOT = Path(__file__).resolve().parents[3]

# Directory where original uploaded documents are stored
UPLOAD_DIRECTORY = PROJECT_ROOT / "storage" / "uploads"


def save_uploaded_file(
    contents: bytes,
    filename: str
) -> tuple[str, str]:
    """
    Persist an uploaded document to local storage.

    Returns:
        document_id: Unique identifier for the document.
        storage_path: Relative path to the saved file.
    """

    UPLOAD_DIRECTORY.mkdir(
        parents=True,
        exist_ok=True
    )

    document_id = str(uuid4())

    # Preserve the file extension, not the original filename.
    extension = Path(filename).suffix.lower()

    stored_filename = f"{document_id}{extension}"
    file_path = UPLOAD_DIRECTORY / stored_filename

    file_path.write_bytes(contents)

    # Store a relative path rather than an absolute machine-specific path.
    storage_path = str(
        file_path.relative_to(PROJECT_ROOT)
    )

    return document_id, storage_path

def delete_uploaded_file(storage_path: str) -> None:
    """
    Delete an uploaded file if its database operation fails.
    Only files inside the configured upload directory can be deleted.
    """

    upload_directory = UPLOAD_DIRECTORY.resolve()
    file_path = (PROJECT_ROOT / storage_path).resolve()

    if file_path.parent != upload_directory:
        raise ValueError("Invalid upload path.")

    file_path.unlink(missing_ok=True)