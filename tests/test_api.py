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
