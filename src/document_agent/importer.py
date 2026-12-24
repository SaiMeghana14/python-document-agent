
from pathlib import Path

from sqlalchemy.orm import Session

from document_agent.catalogue import CATALOGUE_PATH, load_catalogue, save_document
from document_agent.chunking import chunk_document
from document_agent.db_catalogue import (
    delete_document_chunks,
    delete_document_pages,
    get_engine,
    load_documents,
    save_document_chunks,
    save_document_pages,
    save_document_to_db,
    update_document_page_count,
    update_document_status,
)
from document_agent.db_models import DocumentRecord
from document_agent.gemini_service import generate_embedding
from document_agent.models import create_document
from document_agent.readers import NoExtractableTextError, read_document
from document_agent.storage import STORAGE_DIR, calculate_hash, copy_to_storage

SUPPORTED_EXTENSIONS = {
    ".txt",
    ".md",
    ".csv",
    ".pdf",
    ".png",
    ".jpg",
    ".jpeg",
}

def import_folder(
    folder: str | Path,
    catalogue_path: Path | None = None,
    storage_dir: Path | None = None,
    db_session: Session | None = None,
    user_id: str | None = None,
) -> dict[str, int | list[str]]:
    """Import supported files and track their processing status."""
    input_folder = Path(folder).resolve()

    if not input_folder.exists():
        raise FileNotFoundError(f"Folder not found: {folder}")

    if not input_folder.is_dir():
        raise NotADirectoryError(f"Not a folder: {folder}")

    active_catalogue = catalogue_path or CATALOGUE_PATH
    active_storage = storage_dir or STORAGE_DIR
    use_database = catalogue_path is None

    counts = {"imported": 0, "duplicates": 0, "unsupported": 0, "failed": 0}
    errors: list[str] = []

    engine = None
    own_session = False
    session = db_session

    if use_database:
        if session is None:
            engine = get_engine()
            session = Session(engine)
            own_session = True

        records = load_documents(session=session)
        known_hashes = {record.sha256 for record in records}
    else:
        records = load_catalogue(active_catalogue)
        known_hashes = {record.get("sha256") for record in records}

    try:
        for candidate in sorted(input_folder.rglob("*")):
            if candidate.is_symlink():
                resolved_candidate = candidate.resolve()
                if not resolved_candidate.is_relative_to(input_folder):
                    print(f"Skipped unsafe path: {candidate}")
                    counts["failed"] += 1
                    continue

            if not candidate.is_file():
                continue

            resolved_path = candidate.resolve()

            if not resolved_path.is_relative_to(input_folder):
                print(f"Skipped unsafe path: {candidate}")
                counts["failed"] += 1
                continue

            if candidate.suffix.lower() not in SUPPORTED_EXTENSIONS:
                print(f"Unsupported file: {candidate.name}")
                counts["unsupported"] += 1
                continue

            stored_path = None
            document = None

            try:
                file_hash = calculate_hash(resolved_path)

                if file_hash in known_hashes:
                    print(f"Duplicate skipped: {candidate.name}")
                    counts["duplicates"] += 1
                    continue

                stored_path = copy_to_storage(
                    resolved_path,
                    file_hash,
                    active_storage,
                )

                if use_database:
                    document = create_document(
                        name=candidate.name,
                        file_type=candidate.suffix.lower().lstrip("."),
                        file_hash=file_hash,
                        size=resolved_path.stat().st_size,
                        stored_path=str(stored_path),
                    )

                    save_document_to_db(
                        document,
                        session=session,
                        user_id=user_id,
                    )
                    session.commit()

                    known_hashes.add(file_hash)
                    update_document_status(document.id, "processing", session)

                    read_result = read_document(stored_path)

                    if read_result.page_texts is not None:
                        delete_document_pages(document.id, session)
                        save_document_pages(
                            document.id,
                            read_result.page_texts,
                            read_result.page_ocr_used or [],
                            session,
                        )

                    if read_result.page_texts is not None:
                        chunks = chunk_document(read_result.page_texts)

                        embeddings = [
                            generate_embedding(chunk.text)
                            for chunk in chunks
                        ]

                        delete_document_chunks(document.id, session)

                        if chunks:
                            save_document_chunks(
                                document.id,
                                chunks,
                                embeddings,
                                session,
                            )

                    update_document_page_count(
                        document.id,
                        read_result.page_count,
                        session,
                    )
                    update_document_status(document.id, "completed", session)

                else:
                    read_result = read_document(resolved_path)

                    document = create_document(
                        name=candidate.name,
                        file_type=candidate.suffix.lower().lstrip("."),
                        file_hash=file_hash,
                        size=resolved_path.stat().st_size,
                        stored_path=str(stored_path),
                        page_count=read_result.page_count,
                    )

                    save_document(document, active_catalogue)
                    known_hashes.add(file_hash)

                counts["imported"] += 1
                print(f"Imported: {candidate.name}")

            except NoExtractableTextError as error:
                if use_database and document is not None:
                    update_document_status(document.id, "failed", session)
                    known_hashes.add(document.sha256)

                else:
                    if stored_path is not None:
                        stored_path.unlink(missing_ok=True)

                message = f"{candidate.name}: {error}"
                print(f"Failed to process {message}")
                errors.append(message)
                counts["failed"] += 1

            except Exception as error:  # noqa: BLE001
                if use_database and document is not None:
                    session.rollback()

                    saved_document = session.get(
                        DocumentRecord,
                        document.id,
                    )

                    if saved_document is not None:
                        update_document_status(document.id, "failed", session)
                        known_hashes.add(document.sha256)
                    elif stored_path is not None:
                        stored_path.unlink(missing_ok=True)

                elif stored_path is not None:
                    stored_path.unlink(missing_ok=True)

                message = f"{candidate.name}: {error}"
                print(f"Failed to import {message}")
                errors.append(message)
                counts["failed"] += 1

    finally:
        if own_session and session is not None:
            session.close()

        if engine is not None:
            engine.dispose()

    print("\nImport summary")
    for label, count in counts.items():
        print(f"{label.capitalize()}: {count}")

    return {**counts, "errors": errors}
