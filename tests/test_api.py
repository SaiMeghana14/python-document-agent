from pathlib import Path

from sqlalchemy import select

from document_agent import api, importer
from document_agent.api import get_session
from document_agent.db_models import DocumentChunkRecord, DocumentRecord
from document_agent.readers import ReadResult


def test_user_can_retry_failed_document(api_client, monkeypatch):
    def fail_processing(path):
        raise RuntimeError("Simulated processing failure")

    monkeypatch.setattr(importer, "read_document", fail_processing)

    upload_response = api_client.post(
        "/documents",
        files={
            "file": (
                "retry_test.txt",
                b"This document will initially fail.",
                "text/plain",
            )
        },
    )

    assert upload_response.status_code == 500

    documents_response = api_client.get("/documents")
    assert documents_response.status_code == 200

    failed_document = next(
        document
        for document in documents_response.json()
        if document["original_name"] == "retry_test.txt"
    )

    document_id = failed_document["id"]
    assert failed_document["status"] == "failed"

    # Prepare successful processing for the retry.
    monkeypatch.setattr(
        api,
        "read_document",
        lambda path: ReadResult(
            text="First page text. Second page text.",
            page_count=2,
            page_texts=[
                "First page text.",
                "Second page text.",
            ],
            page_ocr_used=[False, False],
        ),
    )

    monkeypatch.setattr(
        api,
        "generate_embedding",
        lambda text: [0.1] * 768,
    )

    # Retry processing.
    retry_response = api_client.post(
        f"/documents/{document_id}/retry"
    )

    assert retry_response.status_code == 200
    assert retry_response.json()["status"] == "completed"

    # Verify that chunks and embeddings were saved.
    session_generator = get_session()
    session = next(session_generator)

    try:
        chunks = session.scalars(
            select(DocumentChunkRecord)
            .where(DocumentChunkRecord.document_id == document_id)
            .order_by(DocumentChunkRecord.chunk_index)
        ).all()

        assert len(chunks) == 2
        assert [chunk.page_number for chunk in chunks] == [1, 2]

        for chunk in chunks:
            assert chunk.content.strip()
            assert len(chunk.embedding) == 768

    finally:
        session_generator.close()

def test_upload_document(api_client):
    response = api_client.post(
        "/documents",
        files={
            "file": (
                "test_upload.txt",
                b"This is an API upload test.",
                "text/plain",
            )
        },
    )

    assert response.status_code == 200
    assert response.json()["message"] == "File uploaded successfully"

def test_unknown_document_id(api_client):
    response = api_client.get("/documents/unknown-id")

    assert response.status_code == 404
    assert response.json()["detail"] == "Document not found"

def test_duplicate_upload(api_client):
    file_content = b"This is a duplicate upload test."

    first_response = api_client.post(
        "/documents",
        files={"file": ("duplicate.txt", file_content, "text/plain")},
    )

    second_response = api_client.post(
        "/documents",
        files={"file": ("duplicate.txt", file_content, "text/plain")},
    )

    assert first_response.status_code == 200
    assert second_response.status_code == 409
    assert second_response.json()["detail"] == (
        "This file has already been imported."
    )

def test_user_can_only_see_own_documents(api_client, second_user_token):
    upload_response = api_client.post(
        "/documents",
        files={
            "file": (
                "owner_test.txt",
                b"This document belongs to the first user.",
                "text/plain",
            )
        },
    )

    assert upload_response.status_code == 200

    second_user_headers = {
        "Authorization": f"Bearer {second_user_token}"
    }

    response = api_client.get(
        "/documents",
        headers=second_user_headers,
    )

    assert response.status_code == 200
    assert response.json() == []


def test_user_cannot_retrieve_another_users_document(api_client, second_user_token):
    upload_response = api_client.post(
        "/documents",
        files={
            "file": (
                "private_test.txt",
                b"This is a private document.",
                "text/plain",
            )
        },
    )

    document_id = upload_response.json()["id"]

    second_user_headers = {
        "Authorization": f"Bearer {second_user_token}"
    }

    response = api_client.get(
        f"/documents/{document_id}",
        headers=second_user_headers,
    )

    assert response.status_code == 404


def test_user_cannot_delete_another_users_document(api_client, second_user_token):
    upload_response = api_client.post(
        "/documents",
        files={
            "file": (
                "delete_test.txt",
                b"This document must not be deleted by another user.",
                "text/plain",
            )
        },
    )

    document_id = upload_response.json()["id"]

    second_user_headers = {
        "Authorization": f"Bearer {second_user_token}"
    }

    response = api_client.delete(
        f"/documents/{document_id}",
        headers=second_user_headers,
    )

    assert response.status_code == 404

    # The original owner can still retrieve the document.
    owner_response = api_client.get(f"/documents/{document_id}")

    assert owner_response.status_code == 200


def test_user_can_delete_own_document(api_client):
    upload_response = api_client.post(
        "/documents",
        files={
            "file": (
                "my_document.txt",
                b"This is my document.",
                "text/plain",
            )
        },
    )

    document_id = upload_response.json()["id"]

    response = api_client.delete(f"/documents/{document_id}")

    assert response.status_code == 200
    assert response.json()["message"] == "Document deleted successfully"

    retrieve_response = api_client.get(f"/documents/{document_id}")

    assert retrieve_response.status_code == 404

def test_user_cannot_retry_completed_document(api_client):
    upload_response = api_client.post(
        "/documents",
        files={
            "file": (
                "completed_test.txt",
                b"This document is already completed.",
                "text/plain",
            )
        },
    )

    assert upload_response.status_code == 200

    document_id = upload_response.json()["id"]

    response = api_client.post(
        f"/documents/{document_id}/retry"
    )

    assert response.status_code == 400
    assert response.json()["detail"] == (
        "Only failed documents can be retried"
    )

def test_user_cannot_retry_another_users_document(
    api_client, second_user_token, monkeypatch
):
    def fail_processing(path):
        raise RuntimeError("Simulated processing failure")

    monkeypatch.setattr(importer, "read_document", fail_processing)

    upload_response = api_client.post(
        "/documents",
        files={
            "file": (
                "private_retry.txt",
                b"This document belongs to the first user.",
                "text/plain",
            )
        },
    )

    assert upload_response.status_code == 500

    documents_response = api_client.get("/documents")
    document_id = documents_response.json()[0]["id"]

    second_user_headers = {
        "Authorization": f"Bearer {second_user_token}"
    }

    response = api_client.post(
        f"/documents/{document_id}/retry",
        headers=second_user_headers,
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Document not found"

def test_retry_fails_when_stored_file_is_missing(api_client, monkeypatch):
    def fail_processing(path):
        raise RuntimeError("Simulated processing failure")

    monkeypatch.setattr(importer, "read_document", fail_processing)

    upload_response = api_client.post(
        "/documents",
        files={
            "file": (
                "missing_file.txt",
                b"This file will be removed.",
                "text/plain",
            )
        },
    )

    assert upload_response.status_code == 500

    documents_response = api_client.get("/documents")
    document_id = documents_response.json()[0]["id"]

    # Retrieve the stored path directly from the database.
    session_generator = get_session()
    session = next(session_generator)

    try:
        document = session.scalar(
            select(DocumentRecord).where(
                DocumentRecord.id == document_id
            )
        )
        document_path = Path(document.stored_path)
    finally:
        session_generator.close()

    # Delete the stored file.
    document_path.unlink()

    response = api_client.post(
        f"/documents/{document_id}/retry"
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Stored document file not found"