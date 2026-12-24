import os
from datetime import datetime

from dotenv import load_dotenv
from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session

from document_agent.chunking import DocumentChunk
from document_agent.db_models import (
    DocumentChunkRecord,
    DocumentPageRecord,
    DocumentRecord,
)
from document_agent.models import Document

load_dotenv()

def get_engine():
    database_url = os.getenv("DATABASE_URL")

    if not database_url:
        raise ValueError("DATABASE_URL is not set")

    return create_engine(database_url)

def load_documents(session: Session | None = None) -> list[DocumentRecord]:
    if session is not None:
        return list(
            session.scalars(
                select(DocumentRecord).order_by(DocumentRecord.imported_at)
            ).all()
        )

    engine = get_engine()
    try:
        with Session(engine) as db_session:
            return list(
                db_session.scalars(
                    select(DocumentRecord).order_by(DocumentRecord.imported_at)
                ).all()
            )
    finally:
        engine.dispose()

def save_document_to_db(
    document: Document,
    session: Session | None = None,
    user_id: str | None = None,
) -> None:
    record = DocumentRecord(
        id=document.id,
        user_id=user_id,
        original_name=document.original_name,
        file_type=document.file_type,
        sha256=document.sha256,
        size_bytes=document.size_bytes,
        size_readable=document.size_readable,
        stored_path=document.stored_path,
        status=document.status,
        imported_at=datetime.fromisoformat(document.imported_at),
        page_count=document.page_count,
    )

    if session is not None:
        session.add(record)
        return

    engine = get_engine()
    try:
        with Session(engine) as db_session:
            db_session.add(record)
            db_session.commit()
    finally:
        engine.dispose()

def update_document_status(
    document_id: str,
    status: str,
    session: Session,
) -> None:
    document = session.get(DocumentRecord, document_id)

    if document is None:
        raise ValueError("Document not found")

    document.status = status

    try:
        session.commit()
    except Exception:
        session.rollback()
        raise

def save_document_pages(
    document_id: str,
    page_texts: list[str],
    page_ocr_used: list[bool],
    session: Session,
) -> None:
    if len(page_texts) != len(page_ocr_used):
        raise ValueError("Page text and OCR information must have the same length")

    try:
        for page_number, (page_text, ocr_used) in enumerate(
            zip(page_texts, page_ocr_used, strict=True),
            start=1,
        ):
            page = DocumentPageRecord(
                document_id=document_id,
                page_number=page_number,
                extracted_text=page_text,
                ocr_used=ocr_used,
            )
            session.add(page)

        session.commit()
    except Exception:
        session.rollback()
        raise

def load_document_pages(
    document_id: str,
    session: Session,
) -> list[DocumentPageRecord]:
    return list(
        session.scalars(
            select(DocumentPageRecord)
            .where(DocumentPageRecord.document_id == document_id)
            .order_by(DocumentPageRecord.page_number)
        ).all()
    )

def delete_document_pages(
    document_id: str,
    session: Session,
) -> None:
    try:
        session.query(DocumentPageRecord).filter(
            DocumentPageRecord.document_id == document_id
        ).delete()
        session.commit()
    except Exception:
        session.rollback()
        raise

def update_document_page_count(
    document_id: str,
    page_count: int | None,
    session: Session,
) -> None:
    document = session.get(DocumentRecord, document_id)

    if document is None:
        raise ValueError("Document not found")

    document.page_count = page_count

    try:
        session.commit()
    except Exception:
        session.rollback()
        raise

def delete_document_chunks(
    document_id: str,
    session: Session,
) -> None:
    """Delete existing chunks belonging to a document."""
    try:
        session.query(DocumentChunkRecord).filter(
            DocumentChunkRecord.document_id == document_id
        ).delete()
        session.commit()
    except Exception:
        session.rollback()
        raise

def save_document_chunks(
    document_id: str,
    chunks: list[DocumentChunk],
    embeddings: list[list[float]],
    session: Session,
) -> None:
    """Save document chunks and their Gemini embeddings."""
    if len(chunks) != len(embeddings):
        raise ValueError("Each document chunk must have one embedding")

    try:
        for chunk, embedding in zip(chunks, embeddings, strict=True):
            record = DocumentChunkRecord(
                document_id=document_id,
                chunk_index=chunk.chunk_index,
                page_number=chunk.page_number,
                content=chunk.text,
                embedding=embedding,
            )
            session.add(record)

        session.commit()
    except Exception:
        session.rollback()
        raise