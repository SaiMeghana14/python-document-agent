import os

import pytest
from dotenv import load_dotenv
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from document_agent import api, db_catalogue, importer
from document_agent.api import app, get_session
from document_agent.db_models import Base


@pytest.fixture
def input_folder(tmp_path):
    folder = tmp_path / "input"
    folder.mkdir()
    return folder

@pytest.fixture
def db_session(monkeypatch):
    load_dotenv()

    database_url = os.getenv("TEST_DATABASE_URL")
    if not database_url:
        pytest.fail("TEST_DATABASE_URL is not configured")

    test_engine = create_engine(database_url)
    Base.metadata.create_all(test_engine)

    monkeypatch.setattr(importer, "get_engine", lambda: test_engine)

    with Session(test_engine) as session:
        yield session

    session.close()
    Base.metadata.drop_all(test_engine)
    test_engine.dispose()

@pytest.fixture
def api_client(tmp_path, monkeypatch):
    load_dotenv()

    database_url = os.getenv("TEST_DATABASE_URL")
    if not database_url:
        pytest.fail("TEST_DATABASE_URL is not configured")

    test_engine = create_engine(database_url)
    Base.metadata.create_all(test_engine)
    monkeypatch.setattr(api, "engine", test_engine)

    def override_get_session():
        with Session(test_engine) as session:
            yield session

    app.dependency_overrides[get_session] = override_get_session

    test_storage = tmp_path / "storage"
    test_storage.mkdir()

    monkeypatch.setattr(db_catalogue, "get_engine", lambda: test_engine)
    monkeypatch.setattr(importer, "STORAGE_DIR", test_storage)
    monkeypatch.setattr(api, "STORAGE_DIR", test_storage)

    with TestClient(app) as client:
        # Register a test user.
        client.post(
            "/register",
            json={
                "email": "test@example.com",
                "password": "testpassword123",
            },
        )

        # Log in and obtain an access token.
        login_response = client.post(
            "/login",
            json={
                "email": "test@example.com",
                "password": "testpassword123",
            },
        )

        assert login_response.status_code == 200

        access_token = login_response.json()["access_token"]

        # Send the token with subsequent requests.
        client.headers.update(
            {"Authorization": f"Bearer {access_token}"}
        )

        yield client

    app.dependency_overrides.clear()
    Base.metadata.drop_all(test_engine)
    test_engine.dispose()

@pytest.fixture
def second_user_token(api_client):
    # Register a second test user.
    register_response = api_client.post(
        "/register",
        json={
            "email": "second@example.com",
            "password": "secondpassword123",
        },
    )

    assert register_response.status_code == 201

    # Log in as the second user.
    login_response = api_client.post(
        "/login",
        json={
            "email": "second@example.com",
            "password": "secondpassword123",
        },
    )

    assert login_response.status_code == 200

    return login_response.json()["access_token"]
