import os
from datetime import datetime

from dotenv import load_dotenv
from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session

from document_agent.db_models import DocumentRecord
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
        try:
            session.add(record)
            session.commit()
        except Exception:
            session.rollback()
            raise
        return

    engine = get_engine()
    try:
        with Session(engine) as db_session:
            db_session.add(record)
            db_session.commit()
    finally:
        engine.dispose()
