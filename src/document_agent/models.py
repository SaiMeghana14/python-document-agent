from dataclasses import asdict, dataclass
from datetime import UTC, datetime
from uuid import uuid4


@dataclass
class Document:
    id: str
    original_name: str
    file_type: str
    sha256: str
    size_bytes: int
    size_readable: str
    stored_path: str
    status: str
    imported_at: str
    page_count: int | None = None

def format_file_size(size_bytes: int) -> str:
    """Convert bytes into KB or MB."""
    size_kb = size_bytes / 1024

    if size_kb < 1024:
        return f"{size_kb:.2f} KB"

    size_mb = size_kb / 1024
    return f"{size_mb:.2f} MB"

def create_document(
    name: str,
    file_type: str,
    file_hash: str,
    size: int,

    stored_path: str,
    page_count: int | None = None,
) -> Document:
    """Create a document record with a new ID and import timestamp."""
    return Document(
        id=str(uuid4()),
        original_name=name,
        file_type=file_type,
        sha256=file_hash,
        size_bytes=size,
        size_readable=format_file_size(size),
        stored_path=stored_path,
        status="imported",
        imported_at=datetime.now(UTC).isoformat(),
        page_count=page_count,
    )


def document_to_dict(document: Document) -> dict:
    return asdict(document)
