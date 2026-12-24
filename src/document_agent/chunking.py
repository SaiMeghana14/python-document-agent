
from dataclasses import dataclass

CHUNK_SIZE = 1000
CHUNK_OVERLAP = 200


@dataclass
class DocumentChunk:
    text: str
    page_number: int
    chunk_index: int


def split_text_into_chunks(
    text: str,
    page_number: int,
    start_index: int = 0,
) -> list[DocumentChunk]:
    """Split page text into smaller overlapping chunks."""
    if not text.strip():
        return []

    chunks = []
    start = 0
    chunk_index = start_index

    while start < len(text):
        end = start + CHUNK_SIZE

        if end < len(text):
            boundary = text.rfind(" ", start, end)

            if boundary > start:
                end = boundary

        chunk_text = text[start:end].strip()

        if chunk_text:
            chunks.append(
                DocumentChunk(
                    text=chunk_text,
                    page_number=page_number,
                    chunk_index=chunk_index,
                )
            )
            chunk_index += 1

        if end >= len(text):
            break

        start = end - CHUNK_OVERLAP

    return chunks


def chunk_document(page_texts: list[str]) -> list[DocumentChunk]:
    """Create chunks from all document pages."""
    all_chunks = []
    chunk_index = 0

    for page_number, page_text in enumerate(page_texts, start=1):
        page_chunks = split_text_into_chunks(
            text=page_text,
            page_number=page_number,
            start_index=chunk_index,
        )

        all_chunks.extend(page_chunks)
        chunk_index += len(page_chunks)

    return all_chunks
