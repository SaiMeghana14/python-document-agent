import logging

logger = logging.getLogger(__name__)

import tempfile
from datetime import datetime
from pathlib import Path
from uuid import uuid4

import jwt
from fastapi import Depends, FastAPI, File, HTTPException, Query, UploadFile
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from jwt.exceptions import InvalidTokenError
from pydantic import BaseModel, EmailStr, Field
from sqlalchemy import select
from sqlalchemy.orm import Session

from document_agent.chunking import chunk_document
from document_agent.db_catalogue import (
    delete_document_chunks,
    delete_document_pages,
    get_engine,
    load_document_pages,
    save_document_chunks,
    save_document_pages,
    update_document_page_count,
    update_document_status,
)
from document_agent.db_models import (
    DocumentChunkRecord,
    DocumentPageRecord,
    DocumentRecord,
    UserRecord,
)
from document_agent.gemini_service import generate_embedding
from document_agent.importer import SUPPORTED_EXTENSIONS, import_folder
from document_agent.readers import read_document
from document_agent.retrieval import answer_question
from document_agent.security import (
    ALGORITHM,
    SECRET_KEY,
    create_access_token,
    hash_password,
    verify_password,
)
from document_agent.storage import STORAGE_DIR, calculate_hash

app = FastAPI(title="Document Agent API")
engine = get_engine()
bearer_scheme = HTTPBearer(auto_error=False)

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
    id: str
    filename: str

class UserRegister(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8)

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class QuestionRequest(BaseModel):
    question: str = Field(min_length=1, max_length=2000)

class UserResponse(BaseModel):
    id: str
    email: str
    message: str

def get_session():
    with Session(engine) as session:
        yield session

def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
    session: Session = Depends(get_session),
):
    if credentials is None:
        raise HTTPException(
            status_code=401,
            detail="Authentication required",
        )

    try:
        payload = jwt.decode(
            credentials.credentials,
            SECRET_KEY,
            algorithms=[ALGORITHM],
        )
        user_id = payload.get("sub")

        if user_id is None:
            raise HTTPException(
                status_code=401,
                detail="Invalid authentication token",
            )

    except InvalidTokenError:
        raise HTTPException(
            status_code=401,
            detail="Invalid or expired token",
        ) from None

    current_user = session.get(UserRecord, user_id)

    if current_user is None:
        raise HTTPException(
            status_code=401,
            detail="User not found",
        )

    return current_user

@app.get("/")
def home():
    return {"message": "Document Agent API is running"}

@app.get("/documents", response_model=list[DocumentResponse])
def list_documents(
    file_type: str | None = None,
    limit: int = Query(default=100, ge=1, le=500),
    session: Session = Depends(get_session),
    current_user: UserRecord = Depends(get_current_user),
):
    statement = (
        select(DocumentRecord)
        .where(DocumentRecord.user_id == current_user.id)
        .order_by(DocumentRecord.imported_at)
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
    current_user: UserRecord = Depends(get_current_user),
):
    document = session.scalar(
        select(DocumentRecord).where(
            DocumentRecord.id == document_id,
            DocumentRecord.user_id == current_user.id,
        )
    )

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
        "preview": result.text[:500],
    }


@app.get("/documents/{document_id}/pages")
def get_document_pages(
    document_id: str,
    session: Session = Depends(get_session),
    current_user: UserRecord = Depends(get_current_user),
):
    document = session.scalar(
        select(DocumentRecord).where(
            DocumentRecord.id == document_id,
            DocumentRecord.user_id == current_user.id,
        )
    )

    if document is None:
        raise HTTPException(
            status_code=404,
            detail="Document not found",
        )

    pages = session.scalars(
        select(DocumentPageRecord)
        .where(DocumentPageRecord.document_id == document_id)
        .order_by(DocumentPageRecord.page_number)
    ).all()

    return [
        {
            "page_number": page.page_number,
            "extracted_text": page.extracted_text,
            "ocr_used": page.ocr_used,
        }
        for page in pages
    ]

@app.post("/documents/{document_id}/retry")
def retry_document(
    document_id: str,
    session: Session = Depends(get_session),
    current_user: UserRecord = Depends(get_current_user),
):
    document = session.scalar(
        select(DocumentRecord).where(
            DocumentRecord.id == document_id,
            DocumentRecord.user_id == current_user.id,
        )
    )

    if document is None:
        raise HTTPException(
            status_code=404,
            detail="Document not found",
        )

    if document.status != "failed":
        raise HTTPException(
            status_code=400,
            detail="Only failed documents can be retried",
        )

    stored_path = Path(document.stored_path).resolve()
    storage_root = STORAGE_DIR.resolve()

    if not stored_path.is_relative_to(storage_root) or not stored_path.is_file():
        raise HTTPException(
            status_code=404,
            detail="Stored document file not found",
        )

    try:
        update_document_status(document.id, "processing", session)
        result = read_document(stored_path)

        if result.page_texts is not None:
            delete_document_pages(document.id, session)
            save_document_pages(
                document.id,
                result.page_texts,
                result.page_ocr_used or [],
                session,
            )

            chunks = chunk_document(result.page_texts)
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
            result.page_count,
            session,
        )
        update_document_status(document.id, "completed", session)

        return {
            "message": "Document processed successfully",
            "id": document.id,
            "status": document.status,
        }

    except Exception as error:
        session.rollback()
        update_document_status(document.id, "failed", session)

        raise HTTPException(
            status_code=500,
            detail=f"Document processing failed: {error}",
        ) from error

@app.delete("/documents/{document_id}")
def delete_document(
    document_id: str,
    session: Session = Depends(get_session),
    current_user: UserRecord = Depends(get_current_user),
):
    document = session.scalar(
        select(DocumentRecord).where(
            DocumentRecord.id == document_id,
            DocumentRecord.user_id == current_user.id,
        )
    )

    if document is None:
        raise HTTPException(
            status_code=404,
            detail="Document not found",
        )

    stored_path = Path(document.stored_path).resolve()
    storage_root = STORAGE_DIR.resolve()

    if not stored_path.is_relative_to(storage_root):
        raise HTTPException(
            status_code=404,
            detail="Stored document file not found",
        )

    try:
        session.delete(document)
        session.commit()
    except Exception:
        session.rollback()
        raise

    stored_path.unlink(missing_ok=True)

    return {
        "message": "Document deleted successfully",
        "id": document_id,
    }

@app.post("/documents", response_model=UploadResponse)
def upload_document(
    file: UploadFile = File(...),
    session: Session = Depends(get_session),
    current_user: UserRecord = Depends(get_current_user),
):
    filename = (file.filename or "").replace("\\", "/").split("/")[-1]

    if not filename:
        raise HTTPException(
            status_code=400,
            detail="Invalid filename",
        )

    extension = Path(filename).suffix.lower()

    if extension not in SUPPORTED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail="Unsupported file type",
        )

    with tempfile.TemporaryDirectory() as temp_folder:
        file_path = Path(temp_folder) / filename
        file_path.write_bytes(file.file.read())

        file_hash = calculate_hash(file_path)

        result = import_folder(
            temp_folder,
            db_session=session,
            user_id=current_user.id,
        )

    if result["duplicates"]:
        raise HTTPException(
            status_code=409,
            detail="This file has already been imported.",
        )

    if result["failed"]:
        error_messages = result["errors"]

        is_no_text_error = any(
            "No readable text" in message
            or "No extractable text" in message
            for message in error_messages
        )

        raise HTTPException(
            status_code=422 if is_no_text_error else 500,
            detail={
                "message": "Document processing failed.",
                "errors": error_messages,
            },
        )

    if result["imported"]:
        document = session.scalar(
            select(DocumentRecord).where(
                DocumentRecord.sha256 == file_hash,
                DocumentRecord.user_id == current_user.id,
            )
        )

        if document is None:
            raise HTTPException(
                status_code=500,
                detail="Document was imported but could not be retrieved.",
            )

        return {
            "message": "File uploaded successfully",
            "id": document.id,
            "filename": filename,
        }

    raise HTTPException(
        status_code=400,
        detail="File could not be imported.",
    )

@app.post("/register", response_model=UserResponse, status_code=201)
def register_user(
    user: UserRegister,
    session: Session = Depends(get_session),
):
    email = str(user.email).lower()
    existing_user = session.scalar(select(UserRecord).where(UserRecord.email == email))

    if existing_user:
        raise HTTPException(
            status_code=409,
            detail="Email is already registered",
        )

    new_user = UserRecord(
        id=str(uuid4()),
        email=email,
        hashed_password=hash_password(user.password),
    )

    try:
        session.add(new_user)
        session.commit()
        session.refresh(new_user)
    except Exception:
        session.rollback()
        raise

    return {
        "id": new_user.id,
        "email": new_user.email,
        "message": "User registered successfully",
    }

@app.post("/documents/reindex")
def reindex_documents(
    session: Session = Depends(get_session),
    current_user: UserRecord = Depends(get_current_user),
):
    documents = session.scalars(
        select(DocumentRecord).where(
            DocumentRecord.user_id == current_user.id,
            DocumentRecord.status == "completed",
        )
    ).all()

    processed = 0
    skipped = 0
    failed = []

    for document in documents:
        try:
            existing_chunks = session.scalar(
                select(DocumentChunkRecord.id)
                .where(
                    DocumentChunkRecord.document_id == document.id
                )
                .limit(1)
            )

            if existing_chunks is not None:
                skipped += 1
                continue

            pages = load_document_pages(document.id, session)

            if not pages or not any(
                page.extracted_text.strip() for page in pages
            ):
                skipped += 1
                continue

            page_texts = [
                page.extracted_text
                for page in pages
            ]

            chunks = chunk_document(page_texts)

            if not chunks:
                skipped += 1
                continue

            embeddings = [
                generate_embedding(chunk.text)
                for chunk in chunks
            ]

            save_document_chunks(
                document.id,
                chunks,
                embeddings,
                session,
            )

            processed += 1

        except Exception:  # noqa: BLE001
            session.rollback()
            failed.append(document.original_name)
            
    return {
        "message": "Document reindexing completed",
        "processed": processed,
        "skipped": skipped,
        "failed": failed,
    }

@app.post("/documents/ask")
def ask_documents(
    request: QuestionRequest,
    session: Session = Depends(get_session),
    current_user: UserRecord = Depends(get_current_user),
):
    if not request.question.strip():
        raise HTTPException(
            status_code=422,
            detail="Question cannot be empty",
        )

    try:
        result = answer_question(
            question=request.question,
            user_id=current_user.id,
            session=session,
        )
        return result

    except Exception as error:
        logger.exception("Failed to generate an answer")
        raise HTTPException(
            status_code=502,
            detail="Could not generate an answer from the uploaded documents.",
        ) from error

@app.post("/login")
def login_user(
    user: UserLogin,
    session: Session = Depends(get_session),
):
    email = str(user.email).lower()

    existing_user = session.scalar(
        select(UserRecord).where(UserRecord.email == email)
    )

    if existing_user is None:
        raise HTTPException(
            status_code=401,
            detail="Invalid email or password",
        )

    if not verify_password(user.password, existing_user.hashed_password):
        raise HTTPException(
            status_code=401,
            detail="Invalid email or password",
        )

    access_token = create_access_token(
        data={"sub": existing_user.id}
    )

    return {
        "access_token": access_token,
        "token_type": "bearer",
    }

@app.get("/users/me")
def get_logged_in_user(
    current_user: UserRecord = Depends(get_current_user),
):
    return {
        "id": current_user.id,
        "email": current_user.email,
    }