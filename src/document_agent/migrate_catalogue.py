import os
from datetime import datetime
from pathlib import Path
from dotenv import load_dotenv
from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session
from document_agent.catalogue import load_catalogue
from document_agent.db_models import DocumentRecord

load_dotenv()

def migrate_catalogue() -> None:
    database_url = os.getenv("DATABASE_URL")

    if not database_url:
        raise ValueError("DATABASE_URL is not set")

    engine = create_engine(database_url)

    records = load_catalogue()
    migrated_count = 0
    skipped_count = 0

    with Session(engine) as session:
        for record in records:
            existing = session.scalar(
                select(DocumentRecord).where(
                    DocumentRecord.id == record["id"]
                )
            )

            if existing:
                skipped_count += 1
                continue

            document = DocumentRecord(
                id=record["id"],
                original_name=record["original_name"],
                file_type=record["file_type"],
                sha256=record["sha256"],
                size_bytes=record["size_bytes"],
                size_readable=record["size_readable"],
                stored_path=record["stored_path"],
                status=record["status"],
                imported_at=datetime.fromisoformat(record["imported_at"]),
                page_count=record["page_count"],
            )

            session.add(document)
            migrated_count += 1

        session.commit()

    engine.dispose()

    print(f"Records migrated: {migrated_count}")
    print(f"Records skipped: {skipped_count}")

if __name__ == "__main__":
    migrate_catalogue()