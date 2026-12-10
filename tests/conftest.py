import os

import pytest
from dotenv import load_dotenv
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from document_agent import db_catalogue, importer
from document_agent.api import app, get_session
from document_agent.db_models import Base


@pytest.fixture
def input_folder(tmp_path):
    folder = tmp_path / "input"
    folder.mkdir()
    return folder


@pytest.fixture
def api_client(tmp_path, monkeypatch):
    load_dotenv()

    database_url = os.getenv("TEST_DATABASE_URL")
    if not database_url:
        pytest.fail("TEST_DATABASE_URL is not configured")

    test_engine = create_engine(database_url)
    Base.metadata.create_all(test_engine)

    def override_get_session():
        with Session(test_engine) as session:
            yield session

    app.dependency_overrides[get_session] = override_get_session

    test_storage = tmp_path / "storage"
    test_storage.mkdir()

    monkeypatch.setattr(db_catalogue, "get_engine", lambda: test_engine)
    monkeypatch.setattr(importer, "STORAGE_DIR", test_storage)

    with TestClient(app) as client:
        yield client

    app.dependency_overrides.clear()
    Base.metadata.drop_all(test_engine)
    test_engine.dispose()
