
from datetime import UTC, datetime
from types import SimpleNamespace
from uuid import uuid4

from document_agent import retrieval
from document_agent.db_models import (
    DocumentChunkRecord,
    DocumentRecord,
    UserRecord,
)


def test_search_returns_relevant_chunks_for_current_user(
    db_session,
    monkeypatch,
):
    user_id = str(uuid4())
    other_user_id = str(uuid4())

    user = UserRecord(
        id=user_id,
        email="retrieval@example.com",
        hashed_password="test_hash",
    )

    other_user = UserRecord(
        id=other_user_id,
        email="other@example.com",
        hashed_password="test_hash",
    )
    db_session.add_all([user, other_user])
    db_session.flush()

    document = DocumentRecord(
        id=str(uuid4()),
        user_id=user_id,
        original_name="test.txt",
        file_type="txt",
        sha256="a" * 64,
        size_bytes=100,
        size_readable="0.10 KB",
        stored_path="test.txt",
        status="completed",
        imported_at=datetime.now(UTC),
        page_count=1,
    )

    other_document = DocumentRecord(
        id=str(uuid4()),
        user_id=other_user_id,
        original_name="other.txt",
        file_type="txt",
        sha256="b" * 64,
        size_bytes=100,
        size_readable="0.10 KB",
        stored_path="other.txt",
        status="completed",
        imported_at=datetime.now(UTC),
        page_count=1,
    )

    db_session.add_all([document, other_document])
    db_session.flush()

    relevant_embedding = [1.0] + [0.0] * 767
    unrelated_embedding = [0.0, 1.0] + [0.0] * 766

    chunks = [
        DocumentChunkRecord(
            document_id=document.id,
            chunk_index=0,
            page_number=1,
            content="The product costs 500 rupees.",
            embedding=relevant_embedding,
        ),
        DocumentChunkRecord(
            document_id=document.id,
            chunk_index=1,
            page_number=1,
            content="This is unrelated information.",
            embedding=unrelated_embedding,
        ),
        DocumentChunkRecord(
            document_id=other_document.id,
            chunk_index=0,
            page_number=1,
            content="Another user's private information.",
            embedding=relevant_embedding,
        ),
    ]

    db_session.add_all(chunks)
    db_session.commit()

    monkeypatch.setattr(
        retrieval,
        "generate_embedding",
        lambda *args, **kwargs: relevant_embedding,
    )

    results = retrieval.search_document_chunks(
        question="What is the product price?",
        user_id=user_id,
        session=db_session,
        limit=5,
    )

    assert len(results) == 2
    assert results[0].content == "The product costs 500 rupees."
    assert results[0].page_number == 1
    assert all(
        chunk.document_id == document.id
        for chunk in results
    )

def test_answer_question_uses_retrieved_chunks(
    db_session,
    monkeypatch,
):
    user_id = str(uuid4())

    user = UserRecord(
        id=user_id,
        email="answer@example.com",
        hashed_password="test_hash",
    )
    db_session.add(user)
    db_session.flush()

    document = DocumentRecord(
        id=str(uuid4()),
        user_id=user_id,
        original_name="answer.txt",
        file_type="txt",
        sha256="c" * 64,
        size_bytes=100,
        size_readable="0.10 KB",
        stored_path="answer.txt",
        status="completed",
        imported_at=datetime.now(UTC),
        page_count=1,
    )
    db_session.add(document)
    db_session.flush()

    chunk = DocumentChunkRecord(
        document_id=document.id,
        chunk_index=0,
        page_number=1,
        content="The product costs 500 rupees.",
        embedding=[1.0] + [0.0] * 767,
    )
    db_session.add(chunk)
    db_session.commit()

    monkeypatch.setattr(
        retrieval,
        "generate_embedding",
        lambda *args, **kwargs: [1.0] + [0.0] * 767,
    )

    monkeypatch.setattr(
        retrieval,
        "generate_response",
        lambda question, context: "The product costs 500 rupees.",
    )

    result = retrieval.answer_question(
        question="What is the product price?",
        user_id=user_id,
        session=db_session,
    )

    assert result["answer"] == "The product costs 500 rupees."
    assert len(result["sources"]) == 1
    assert result["sources"][0]["document_id"] == document.id
    assert result["sources"][0]["page_number"] == 1

def test_answer_question_removes_duplicate_sources(
    monkeypatch,
):
    chunks = [
        SimpleNamespace(
            document_id="doc-1",
            page_number=1,
            content="First chunk",
        ),
        SimpleNamespace(
            document_id="doc-1",
            page_number=1,
            content="Second chunk",
        ),
        SimpleNamespace(
            document_id="doc-1",
            page_number=2,
            content="Third chunk",
        ),
    ]

    monkeypatch.setattr(
        retrieval,
        "search_document_chunks",
        lambda **kwargs: chunks,
    )

    monkeypatch.setattr(
        retrieval,
        "generate_response",
        lambda question, context: "Test answer",
    )

    result = retrieval.answer_question(
        question="Test question",
        user_id="test-user",
        session=None,
    )

    assert result["answer"] == "Test answer"
    assert result["sources"] == [
        {
            "document_id": "doc-1",
            "page_number": 1,
        },
        {
            "document_id": "doc-1",
            "page_number": 2,
        },
    ]

