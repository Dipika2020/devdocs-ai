
import pymupdf


class DocumentExtractionError(Exception):
    """Raised when a document cannot be extracted or processed."""


def extract_pdf(contents: bytes) -> list[dict]:
    """
    Extract text from a PDF, preserving the original page numbers.
    """

    try:
        document = pymupdf.open(
            stream=contents,
            filetype="pdf"
        )

        try:
            if document.needs_pass:
                raise DocumentExtractionError(
                    "Password-protected PDFs are not supported."
                )

            extracted_pages = []

            for page_number, page in enumerate(document, start=1):
                text = page.get_text("text").strip()

                if text:
                    extracted_pages.append({
                        "page_number": page_number,
                        "text": text
                    })

            if not extracted_pages:
                raise DocumentExtractionError(
                    "No extractable text found in the PDF."
                )

            return extracted_pages

        finally:
            document.close()

    except DocumentExtractionError:
        raise

    except Exception as error:
        raise DocumentExtractionError(
            "Unable to read the PDF. It may be corrupted or invalid."
        ) from error


def extract_text_file(contents: bytes) -> list[dict]:
    """
    Extract text from TXT and Markdown files.
    """

    try:
        text = contents.decode("utf-8-sig").strip()

    except UnicodeDecodeError as error:
        raise DocumentExtractionError(
            "The document must use UTF-8 text encoding."
        ) from error

    if not text:
        raise DocumentExtractionError(
            "The uploaded document contains no readable text."
        )

    return [{
        "page_number": None,
        "text": text
    }]


def extract_document(
    contents: bytes,
    filename: str
) -> list[dict]:
    """
    Select the appropriate extraction method based on file extension.
    """

    extension = filename.lower().rsplit(".", 1)

    if len(extension) != 2:
        raise DocumentExtractionError(
            "The filename does not have a valid extension."
        )

    file_extension = f".{extension[1]}"

    if file_extension == ".pdf":
        return extract_pdf(contents)

    if file_extension in {".txt", ".md"}:
        return extract_text_file(contents)

    raise DocumentExtractionError(
        "Unsupported document type."
    )
