import tempfile
from datetime import datetime
from pathlib import Path

from fastapi import Depends, FastAPI, File, HTTPException, Query, UploadFile
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.orm import Session

from document_agent.db_catalogue import get_engine
from document_agent.db_models import DocumentRecord
from document_agent.importer import SUPPORTED_EXTENSIONS, import_folder
from document_agent.readers import read_document
from document_agent.storage import STORAGE_DIR

app = FastAPI(title="Document Agent API")
engine = get_engine()

class DocumentResponse(BaseModel):
    id: str
    original_name: str
    file_type: str
    size_bytes: int
    size_readable: str
    status: str
    imported_at: datetime
    page_count: int | None

    model_config = {"from_attributes": True}

class DocumentDetailResponse(DocumentResponse):
    preview: str

class UploadResponse(BaseModel):
    message: str
    filename: str

def get_session():
    with Session(engine) as session:
        yield session

@app.get("/")
def home():
    return {"message": "Document Agent API is running"}

@app.get("/documents", response_model=list[DocumentResponse])
def list_documents(
    file_type: str | None = None,
    limit: int = Query(default=100, ge=1, le=500),
    session: Session = Depends(get_session),
):
    statement = select(DocumentRecord).order_by(
        DocumentRecord.imported_at
    )

    if file_type:
        statement = statement.where(
            DocumentRecord.file_type == file_type.lower().lstrip(".")
        )

    statement = statement.limit(limit)
    documents = session.scalars(statement).all()

    return documents

@app.get(
    "/documents/{document_id}",
    response_model=DocumentDetailResponse,
)
def get_document(
    document_id: str,
    session: Session = Depends(get_session),
):
    document = session.get(DocumentRecord, document_id)

    if document is None:
        raise HTTPException(
            status_code=404,
            detail="Document not found",
        )

    stored_path = Path(document.stored_path).resolve()
    storage_root = STORAGE_DIR.resolve()

    if not stored_path.is_relative_to(storage_root) or not stored_path.is_file():
        raise HTTPException(
            status_code=404,
            detail="Stored document file not found",
        )

    result = read_document(stored_path)

    return {
        "id": document.id,
        "original_name": document.original_name,
        "file_type": document.file_type,
        "size_bytes": document.size_bytes,
        "size_readable": document.size_readable,
        "status": document.status,
        "imported_at": document.imported_at,
        "page_count": document.page_count,
        "preview": result.text[:1000],
    }

@app.post("/documents", response_model=UploadResponse)
def upload_document(
    file: UploadFile = File(...),
    session: Session = Depends(get_session),
):
    filename = (file.filename or "").replace("\\", "/").split("/")[-1]

    if not filename:
        raise HTTPException(status_code=400, detail="Invalid filename")

    extension = Path(filename).suffix.lower()

    if extension not in SUPPORTED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail="Unsupported file type",
        )

    with tempfile.TemporaryDirectory() as temp_folder:
        file_path = Path(temp_folder) / filename
        file_path.write_bytes(file.file.read())

        result = import_folder(temp_folder, db_session=session)

    if result["duplicates"]:
        raise HTTPException(
            status_code=409,
            detail="This file has already been imported.",
        )

    if result["failed"]:
        raise HTTPException(
            status_code=500,
            detail="File import failed.",
        )

    if result["imported"]:
        return {
            "message": "File uploaded successfully",
            "filename": filename,
        }

    raise HTTPException(
        status_code=400,
        detail="File could not be imported.",
    )
