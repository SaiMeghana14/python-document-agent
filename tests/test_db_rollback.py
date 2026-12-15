
from sqlalchemy.orm import Session

from document_agent import db_catalogue, importer
from document_agent.db_models import DocumentRecord


def test_database_write_failure_rolls_back_and_removes_file(
    api_client, input_folder, tmp_path, monkeypatch
):
    source_file = input_folder / "rollback_test.txt"
    source_file.write_text(
        "Testing PostgreSQL rollback behaviour.",
        encoding="utf-8",
    )

    storage_dir = tmp_path / "rollback_storage"
    storage_dir.mkdir()

    original_save = importer.save_document_to_db
    failed_document_ids = []

    def save_with_invalid_status(document, session=None, user_id=None):
        document.status = None
        failed_document_ids.append(document.id)
        original_save(
            document,
            session=session,
            user_id=user_id,
    )

    monkeypatch.setattr(
        importer,
        "save_document_to_db",
        save_with_invalid_status,
    )

    with Session(db_catalogue.get_engine()) as session:
        result = importer.import_folder(
            input_folder,
            storage_dir=storage_dir,
            db_session=session,
        )

        assert result["failed"] == 1
        assert result["imported"] == 0

        failed_document = session.get(
            DocumentRecord,
            failed_document_ids[0],
        )
        assert failed_document is None

    assert list(storage_dir.iterdir()) == []
