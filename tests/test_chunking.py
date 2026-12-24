
from document_agent.chunking import (
    CHUNK_OVERLAP,
    CHUNK_SIZE,
    chunk_document,
    split_text_into_chunks,
)


def test_short_text_creates_one_chunk():
    chunks = split_text_into_chunks("Hello document agent", page_number=1)

    assert len(chunks) == 1
    assert chunks[0].text == "Hello document agent"
    assert chunks[0].page_number == 1


def test_long_text_is_split_into_multiple_chunks():
    text = "A" * 2500

    chunks = split_text_into_chunks(text, page_number=1)

    assert len(chunks) == 3
    assert all(len(chunk.text) <= CHUNK_SIZE for chunk in chunks)


def test_chunks_have_overlap():
    text = "A" * 2500

    chunks = split_text_into_chunks(text, page_number=1)

    assert chunks[0].text[-CHUNK_OVERLAP:] == chunks[1].text[:CHUNK_OVERLAP]


def test_empty_text_returns_no_chunks():
    chunks = split_text_into_chunks("   ", page_number=1)

    assert chunks == []


def test_document_chunks_preserve_page_numbers():
    pages = ["First page content", "Second page content"]

    chunks = chunk_document(pages)

    assert len(chunks) == 2
    assert chunks[0].page_number == 1
    assert chunks[1].page_number == 2


def test_chunk_indexes_are_continuous():
    pages = ["A" * 1500, "B" * 1500]

    chunks = chunk_document(pages)

    assert [chunk.chunk_index for chunk in chunks] == list(range(len(chunks)))
