
from sqlalchemy import select
from sqlalchemy.orm import Session

from document_agent.db_models import (
    DocumentChunkRecord,
    DocumentRecord,
)
from document_agent.gemini_service import (
    generate_embedding,
    generate_response,
)


def search_document_chunks(
    question: str,
    user_id: str,
    session: Session,
    limit: int = 5,
) -> list[DocumentChunkRecord]:
    """Find the most relevant document chunks for a user's question."""
    query_embedding = generate_embedding(
        question,
        task_type="RETRIEVAL_QUERY",
    )

    statement = (
        select(DocumentChunkRecord)
        .join(
            DocumentRecord,
            DocumentChunkRecord.document_id == DocumentRecord.id,
        )
        .where(DocumentRecord.user_id == user_id)
        .order_by(
            DocumentChunkRecord.embedding.cosine_distance(query_embedding)
        )
        .limit(limit)
    )

    return list(session.scalars(statement).all())


def answer_question(
    question: str,
    user_id: str,
    session: Session,
) -> dict:
    """Answer a question using the user's uploaded documents."""
    chunks = search_document_chunks(
        question=question,
        user_id=user_id,
        session=session,
    )

    if not chunks:
        return {
            "answer": "I could not find relevant information in your uploaded documents.",
            "sources": [],
        }

    context = "\n\n".join(
        (
            f"Document ID: {chunk.document_id}\n"
            f"Page: {chunk.page_number}\n"
            f"Content: {chunk.content}"
        )
        for chunk in chunks
    )

    answer = generate_response(question, context)

    sources = []
    seen_sources = set()

    for chunk in chunks:
        source = (
            chunk.document_id,
            chunk.page_number,
        )

        if source not in seen_sources:
            seen_sources.add(source)

            sources.append(
                {
                    "document_id": chunk.document_id,
                    "page_number": chunk.page_number,
                }
            )

    return {
        "answer": answer,
        "sources": sources,
    }
