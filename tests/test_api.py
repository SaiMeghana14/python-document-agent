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
