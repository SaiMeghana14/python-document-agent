from pathlib import Path

import pytest
from reportlab.pdfgen import canvas

from document_agent.catalogue import load_catalogue
from document_agent.db_catalogue import load_document_pages
from document_agent.db_models import (
    DocumentChunkRecord,
    DocumentPageRecord,
    DocumentRecord,
)
from document_agent.importer import import_folder


def test_imports_text_and_csv(input_folder: Path, tmp_path: Path):
    (input_folder / "one.txt").write_text("First file", encoding="utf-8")
    (input_folder / "rows.csv").write_text("id,value\n01,hello\n", encoding="utf-8")
    catalogue = tmp_path / "catalogue.json"
    storage = tmp_path / "storage"

    result = import_folder(input_folder, catalogue, storage)

    assert result["imported"] == 2
    records = load_catalogue(catalogue)
    assert {record["file_type"] for record in records} == {"txt", "csv"}
    assert all(Path(record["stored_path"]).exists() for record in records)


def test_duplicate_content_is_skipped(input_folder: Path, tmp_path: Path):
    (input_folder / "a.txt").write_text("same text", encoding="utf-8")
    (input_folder / "b.txt").write_text("same text", encoding="utf-8")
    catalogue = tmp_path / "catalogue.json"
    result = import_folder(input_folder, catalogue, tmp_path / "storage")
    assert result["imported"] == 1
    assert result["duplicates"] == 1


def test_same_name_different_content_is_kept(input_folder: Path, tmp_path: Path):
    first = input_folder / "first"
    second = input_folder / "second"
    first.mkdir()
    second.mkdir()
    (first / "notes.txt").write_text("first content", encoding="utf-8")
    (second / "notes.txt").write_text("second content", encoding="utf-8")
    result = import_folder(input_folder, tmp_path / "catalogue.json", tmp_path / "storage")
    assert result["imported"] == 2


def test_missing_input_folder_raises(tmp_path: Path):
    with pytest.raises(FileNotFoundError):
        import_folder(tmp_path / "missing", tmp_path / "catalogue.json", tmp_path / "storage")


def test_invalid_image_does_not_stop_batch(input_folder: Path, tmp_path: Path):
    (input_folder / "photo.jpg").write_bytes(b"not a valid image")
    (input_folder / "ok.txt").write_text("valid", encoding="utf-8")

    result = import_folder(input_folder, tmp_path / "catalogue.json", tmp_path / "storage")

    assert result["imported"] == 1
    assert result["failed"] == 1
    assert result["unsupported"] == 0


def test_original_file_is_not_changed(input_folder: Path, tmp_path: Path):
    source = input_folder / "keep.txt"
    source.write_text("keep me", encoding="utf-8")
    before = source.read_bytes()
    import_folder(input_folder, tmp_path / "catalogue.json", tmp_path / "storage")
    assert source.read_bytes() == before


def test_symlink_escape_is_skipped(input_folder: Path, tmp_path: Path):
    outside = tmp_path / "outside.txt"
    outside.write_text("outside", encoding="utf-8")
    link = input_folder / "outside-link.txt"
    try:
        link.symlink_to(outside)
    except (OSError, NotImplementedError):
        pytest.skip("Symlinks are not available on this system")
    result = import_folder(input_folder, tmp_path / "catalogue.json", tmp_path / "storage")
    assert result["imported"] == 0
    assert result["failed"] == 1


@pytest.mark.parametrize("filename", ["bad.bin", "unknown.docx"])
def test_other_extensions_are_unsupported(input_folder: Path, tmp_path: Path, filename: str):
    (input_folder / filename).write_bytes(b"data")
    result = import_folder(input_folder, tmp_path / "catalogue.json", tmp_path / "storage")
    assert result["unsupported"] == 1


def test_reader_error_does_not_stop_later_files(input_folder: Path, tmp_path: Path, monkeypatch):
    from document_agent import importer

    (input_folder / "first.txt").write_text("first", encoding="utf-8")
    (input_folder / "second.txt").write_text("second", encoding="utf-8")
    real_reader = importer.read_document

    def reader_with_one_failure(path):
        if path.name == "first.txt":
            raise RuntimeError("reader failed")
        return real_reader(path)

    monkeypatch.setattr(importer, "read_document", reader_with_one_failure)
    result = importer.import_folder(
        input_folder, tmp_path / "catalogue.json", tmp_path / "storage"
    )
    assert result["failed"] == 1
    assert result["imported"] == 1


def test_storage_directory_symlink_is_rejected(tmp_path: Path):
    from document_agent.storage import copy_to_storage

    source = tmp_path / "source.txt"
    source.write_text("hello", encoding="utf-8")
    outside = tmp_path / "outside"
    outside.mkdir()
    link = tmp_path / "storage-link"
    try:
        link.symlink_to(outside, target_is_directory=True)
    except (OSError, NotImplementedError):
        pytest.skip("Directory symlinks are not available on this system")

    with pytest.raises(ValueError, match="must not be a symlink"):
        copy_to_storage(source, "abc123", link)


def test_text_document_is_marked_completed(
    input_folder: Path,
    tmp_path: Path,
    db_session,
    monkeypatch,
):
    from document_agent import importer

    monkeypatch.setattr(
        importer,
        "generate_embedding",
        lambda text: [0.1] * 768,
    )

    (input_folder / "status.txt").write_text(
        "Test processing status",
        encoding="utf-8",
    )

    result = import_folder(
        input_folder,
        storage_dir=tmp_path / "storage",
        db_session=db_session,
    )

    assert result["imported"] == 1

    document = db_session.query(DocumentRecord).one()

    assert document.original_name == "status.txt"
    assert document.status == "completed"
    assert document.page_count == 1

    pages = load_document_pages(document.id, db_session)

    assert len(pages) == 1
    assert pages[0].page_number == 1
    assert pages[0].extracted_text == "Test processing status"
    assert pages[0].ocr_used is False

    chunks = (
        db_session.query(DocumentChunkRecord)
        .filter_by(document_id=document.id)
        .all()
    )

    assert len(chunks) == 1
    assert chunks[0].chunk_index == 0
    assert chunks[0].page_number == 1
    assert chunks[0].content == "Test processing status"
    assert len(chunks[0].embedding) == 768

def test_pdf_pages_are_saved_in_database(
    input_folder: Path,
    tmp_path: Path,
    db_session,
    monkeypatch,
):
    from document_agent import importer

    monkeypatch.setattr(
        importer,
        "generate_embedding",
        lambda text: [0.1] * 768,
    )

    pdf_path = input_folder / "sample.pdf"

    pdf = canvas.Canvas(str(pdf_path))
    pdf.drawString(100, 750, "First PDF page")
    pdf.showPage()
    pdf.drawString(100, 750, "Second PDF page")
    pdf.save()

    result = import_folder(
        input_folder,
        storage_dir=tmp_path / "storage",
        db_session=db_session,
    )

    assert result["imported"] == 1

    document = db_session.query(DocumentRecord).one()
    pages = (
        db_session.query(DocumentPageRecord)
        .filter_by(document_id=document.id)
        .order_by(DocumentPageRecord.page_number)
        .all()
    )

    assert document.status == "completed"
    assert document.page_count == 2
    assert len(pages) == 2

    assert pages[0].page_number == 1
    assert "First PDF page" in pages[0].extracted_text
    assert pages[0].ocr_used is False

    assert pages[1].page_number == 2
    assert "Second PDF page" in pages[1].extracted_text
    assert pages[1].ocr_used is False

    chunks = (
        db_session.query(DocumentChunkRecord)
        .filter_by(document_id=document.id)
        .all()
    )

    assert len(chunks) >= 2
    assert {chunk.page_number for chunk in chunks} == {1, 2}

    for chunk in chunks:
        assert chunk.content.strip()
        assert len(chunk.embedding) == 768

def test_failed_document_is_retained_for_retry(
    input_folder: Path,
    tmp_path: Path,
    db_session,
    monkeypatch,
):
    from document_agent import importer

    pdf_path = input_folder / "failed.pdf"
    pdf_path.write_bytes(b"invalid pdf content")

    def raise_extraction_error(path):
        raise RuntimeError("PDF extraction failed")

    monkeypatch.setattr(importer, "read_document", raise_extraction_error)

    result = import_folder(
        input_folder,
        storage_dir=tmp_path / "storage",
        db_session=db_session,
    )

    document = db_session.query(DocumentRecord).one()

    assert result["failed"] == 1
    assert document.status == "failed"
    assert Path(document.stored_path).exists()


def test_pdf_ocr_flags_are_saved_correctly(
    input_folder: Path,
    tmp_path: Path,
    db_session,
    monkeypatch,
):
    from document_agent import importer
    from document_agent.readers import ReadResult

    monkeypatch.setattr(
        importer,
        "generate_embedding",
        lambda text: [0.1] * 768,
    )

    pdf_path = input_folder / "mixed.pdf"
    pdf_path.write_bytes(b"sample PDF")

    def mock_read_document(path):
        return ReadResult(
            text="Direct text\nOCR text",
            page_count=2,
            page_texts=["Direct text", "OCR text"],
            page_ocr_used=[False, True],
        )

    monkeypatch.setattr(importer, "read_document", mock_read_document)

    result = import_folder(
        input_folder,
        storage_dir=tmp_path / "storage",
        db_session=db_session,
    )

    document = db_session.query(DocumentRecord).one()

    pages = (
        db_session.query(DocumentPageRecord)
        .filter_by(document_id=document.id)
        .order_by(DocumentPageRecord.page_number)
        .all()
    )

    assert result["imported"] == 1
    assert document.status == "completed"
    assert len(pages) == 2
    assert pages[0].ocr_used is False
    assert pages[1].ocr_used is True
