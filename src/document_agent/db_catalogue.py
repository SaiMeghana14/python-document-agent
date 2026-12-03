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

def load_documents() -> list[DocumentRecord]:
    engine = get_engine()

    with Session(engine) as session:
        documents = session.scalars(
            select(DocumentRecord).order_by(DocumentRecord.imported_at)
        ).all()

        result = list(documents)

    engine.dispose()
    return result

def save_document_to_db(document: Document) -> None:
    engine = get_engine()

    try:
        with Session(engine) as session:
            record = DocumentRecord(
                id=document.id,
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

            session.add(record)
            session.commit()
    finally:
        engine.dispose()