# Python Document Agent

A Python-based document management application for importing, storing, listing and inspecting documents.

The application uses PostgreSQL to store document metadata, SQLAlchemy for database operations, Alembic for database migrations, and FastAPI to provide document-management API endpoints.

It supports TXT, MD, CSV and text-based PDF files, with SHA-256 duplicate detection, file validation, error handling and automated testing.


---

## 1. Features

The application supports:

- Importing `.txt`, `.md`, `.csv` and text-based `.pdf` files.
- Copying accepted documents into managed storage without modifying the original files.
- Storing document metadata in PostgreSQL.
- Retaining JSON catalogue support for applicable workflows.
- Generating SHA-256 hashes to identify duplicate content.
- Skipping documents whose content has already been imported.
- Keeping files with the same name but different content as separate documents.
- Listing imported documents.
- Inspecting document details and extracted content.
- Providing an interactive command-line menu.
- Detecting unsupported file formats.
- Handling PDFs without extractable text.
- Validating input paths to help prevent unsafe file imports.
- Continuing batch imports when an individual file fails.
- Providing REST API endpoints using FastAPI.
- Uploading and retrieving documents through Swagger UI.
- Handling database errors and cleaning up stored files when database saving fails.

**Important:** Image OCR is not implemented. PNG, JPG and JPEG files are unsupported. PDFs must contain extractable text to be imported.

---

## 2. Project Structure

```text
python-document-agent/
│
├── data/
│   └── .gitkeep
│
├── docs/
│   └── assignment-notes.md
│
├── exercises/
│   ├── calculator.py
│   ├── data_tools.py
│   ├── file_tools.py
│   ├── logging_demo.py
│   ├── postgres_connection.py
│   ├── sqlalchemy_connection.py
│   ├── sqlalchemy_model.py
│   └── README.md
│
├── document_migrations/
│   ├── versions/
│   └── env.py
│
├── samples/
│   ├── input/
│   └── manifest.csv
│
├── src/
│   └── document_agent/
│       ├── __init__.py
│       ├── __main__.py
│       ├── api.py
│       ├── catalogue.py
│       ├── cli.py
│       ├── db_catalogue.py
│       ├── db_models.py
│       ├── importer.py
│       ├── interactive.py
│       ├── models.py
│       ├── readers.py
│       └── storage.py
│
├── tests/
│   ├── conftest.py
│   ├── test_api.py
│   ├── test_catalogue.py
│   ├── test_db_rollback.py
│   ├── test_importer.py
│   └── test_readers.py
│
├── .env.example
├── .gitignore
├── .python-version
├── document_alembic.ini
├── pyproject.toml
├── README.md
└── uv.lock
```

*Note: This structure is representative. Check the actual repository before finalizing the file list.*

---

## 3. Technologies Used

| Technology | Purpose |
|---|---|
| Python 3.13 | Main programming language |
| uv | Project and dependency management |
| PostgreSQL | Relational database for document metadata |
| Psycopg | PostgreSQL database driver |
| SQLAlchemy | Database connectivity and ORM models |
| Alembic | Database schema migrations |
| FastAPI | Building REST API endpoints |
| Pydantic | API request and response validation |
| Uvicorn | Running the FastAPI application |
| python-dotenv | Loading environment variables |
| pypdf | Extracting text from PDF files |
| pandas | CSV processing and data analysis |
| NumPy | Array operations |
| pytest | Automated testing |
| Ruff | Python code-quality and lint checks |
| mypy | Static type checking |
| hashlib | SHA-256 content hashing |
| pathlib | File and directory handling |
| argparse | Command-line argument handling |
| logging | Application log messages |

---

## 4. Setup on Windows

### Prerequisites

Install the following:

- Python 3.13
- uv
- PostgreSQL 18

Open PowerShell and navigate to the project folder:

```powershell
cd D:\python-document-agent
```

### Install dependencies

Run:

```powershell
uv sync
```

This creates or updates the virtual environment and installs the dependencies specified in `pyproject.toml` and `uv.lock`.

### Database Configuration

The application uses PostgreSQL to store document metadata.

Create the development and test databases in PostgreSQL:

- `document_agent_dev`
- `document_agent_test`

Create a local `.env` file in the project root.

Add the following configuration:

```env
DATABASE_URL=postgresql+psycopg://username:password@localhost:5432/document_agent_dev
TEST_DATABASE_URL=postgresql+psycopg://username:password@localhost:5432/document_agent_test
```

Replace the username and password with your local PostgreSQL credentials.

The `.env` file contains local database credentials and must not be committed to Git.

The `.env.example` file provides a template without actual credentials.

### Run Database Migrations

Apply the database migrations using Alembic:

```powershell
uv run alembic -c document_alembic.ini upgrade head
```

This creates or updates the database schema according to the migration files.

---

## 5. Running the Document Application

Run the following commands from the project root.

### Display Available Commands

```powershell
uv run docagent --help
```

The command-line application provides three main commands: `import`, `list` and `inspect`.

### Import Documents

```powershell
uv run docagent import samples/input
```

This reads supported files from the input folder, checks their contents and imports accepted documents into managed storage.

### List Imported Documents

```powershell
uv run docagent list
```

This displays imported documents and their available metadata.

### Inspect a Document

```powershell
uv run docagent inspect YOUR_DOCUMENT_ID
```

Replace `YOUR_DOCUMENT_ID` with an actual document ID.

The inspect command displays document details and a preview of its extracted content.

### Run the Interactive Application

```powershell
uv run python -m document_agent.interactive
```

The interactive application provides four menu options:

1. Import documents.
2. List saved documents.
3. Inspect a document.
4. Exit.

---

## 6. FastAPI Application

The project provides a REST API using FastAPI to manage imported documents.

### Start the API Server

Run:

```powershell
uv run uvicorn document_agent.api:app --reload
```

The API runs locally at:

`http://127.0.0.1:8000`

### Swagger UI

Open the following URL in a browser:

`http://127.0.0.1:8000/docs`

Swagger UI allows users to execute API requests and view their responses.

### Available API Endpoints

| HTTP Method | Endpoint | Description |
|---|---|---|
| GET | `/` | Check API status |
| GET | `/documents` | List imported documents |
| GET | `/documents?file_type=pdf` | Filter documents by file type |
| GET | `/documents?limit=10` | Limit the number of returned documents |
| GET | `/documents/{document_id}` | Retrieve document details and preview |
| POST | `/documents` | Upload a document |

### API Error Handling

The API handles common errors using HTTP status codes:

| Status Code | Description |
|---|---|
| 400 | Invalid filename or unsupported file type |
| 404 | Document or stored file not found |
| 409 | Duplicate document upload |
| 500 | File import failure |

The API uses Pydantic response models and request-scoped SQLAlchemy database sessions.

---

## 7. Application Workflow

The document import process follows these steps:

1. The user selects an input folder or uploads a document through the API.
2. The application validates the input path and file type.
3. Supported files are identified.
4. The appropriate reader extracts the document content.
5. A SHA-256 hash is calculated to identify duplicate content.
6. Duplicate documents are skipped.
7. Accepted files are copied into managed storage.
8. Document metadata is saved in PostgreSQL.
9. The user can list and inspect imported documents using the CLI or FastAPI endpoints.

The application handles individual file errors so that one unsupported or invalid document does not stop the entire batch.

---

## 8. PostgreSQL and Database Integration

PostgreSQL is used to store document metadata.

The project uses SQLAlchemy to interact with the database and Alembic to manage schema changes.

### Database Model

The `DocumentRecord` model represents a document in the PostgreSQL database.

It stores information such as:

- Document ID.
- Original filename.
- File type.
- SHA-256 hash.
- File size.
- Stored file path.
- Import status.
- Import timestamp.
- PDF page count.

The SHA-256 column has a unique constraint to prevent duplicate document content from being stored.

### Database Operations

The database integration supports:

- Connecting to PostgreSQL.
- Creating and retrieving document records.
- Listing stored documents.
- Checking for duplicate content.
- Managing database sessions.
- Handling database errors and transaction rollbacks.

### JSON Catalogue Migration

The project includes functionality to migrate existing JSON catalogue records into PostgreSQL while preserving document information and existing stored files.

---

## 9. Alembic Database Migrations

Alembic is used to manage database schema changes.

The migration configuration is stored in `document_alembic.ini`, and migration scripts are maintained in `document_migrations/`.

### Useful Commands

Check the current database revision:

```powershell
uv run alembic -c document_alembic.ini current
```

View migration history:

```powershell
uv run alembic -c document_alembic.ini history
```

Create a new migration:

```powershell
uv run alembic -c document_alembic.ini revision --autogenerate -m "describe schema change"
```

Apply migrations:

```powershell
uv run alembic -c document_alembic.ini upgrade head
```

Roll back one migration:

```powershell
uv run alembic -c document_alembic.ini downgrade -1
```

**Important:** Database credentials must be stored in environment variables or a local `.env` file. Do not commit passwords or other secrets to Git.

---

## 10. Running Tests and Code Checks

### Run the Automated Test Suite

```powershell
python -m pytest -v
```

The tests cover:

- Document reading and importing.
- Duplicate detection.
- Catalogue operations.
- API document uploads.
- API document retrieval.
- Unsupported file uploads.
- Unknown document IDs.
- Database transaction rollback.
- Storage cleanup after a failed database write.

### Run Ruff Checks

```powershell
python -m ruff check src/document_agent tests document_migrations
```

Ruff checks the Python source code for common errors and code-quality issues.

### Run Mypy

```powershell
python -m mypy src
```

Mypy checks type annotations and identifies potential type-related issues.

### Testing Results

The complete pytest suite and Ruff checks were successfully executed during development.

Run the commands again to verify the latest repository changes before submission.

---

## 11. Known Limitations

- OCR is not implemented.
- PNG, JPG and JPEG image files are unsupported.
- PDFs without extractable text cannot be imported.
- The FastAPI application is designed for local use and is not configured as a production deployment.
- PostgreSQL is used as the default database for document metadata.

---

## 12. Python Practice Exercises

The `exercises/` folder contains separate programs covering Python concepts practised during the assignment.

Topics include:

- Functions, parameters and return values.
- Classes, objects and dataclasses.
- Inheritance and object-oriented programming.
- Mutable objects and copying.
- Modules and imports.
- Generators and context managers.
- Exception handling.
- Decorators and type hints.
- File handling and storage.
- CSV processing using pandas.
- Logging and debugging.
- PostgreSQL connectivity.
- SQLAlchemy models and Alembic migrations.

For the complete exercise list and commands, see [`exercises/README.md`](exercises/README.md).

---

## 13. Sample Documents

The `samples/input/` folder contains documents used to test the application.

The samples include:

- Text and Markdown files.
- CSV files.
- Selectable-text PDF files.
- An image-only PDF.
- An image file used to test unsupported file handling.

The `samples/manifest.csv` file records sample filenames and related information.

---

## 14. Assignment Documentation

The assignment work log is maintained in [`docs/assignment-notes.md`](docs/assignment-notes.md).

It records:

- Development environment and setup.
- Application design and implementation.
- Python concepts and practice exercises.
- Database integration and migration practice.
- Testing results.
- Debugging experience.
- Issues encountered and lessons learned.

---

## 15. Project Purpose

This project was developed to practise Python programming fundamentals and apply them to a practical document-management application.

It combines file handling, modular programming, object-oriented concepts, error handling, data processing, PostgreSQL database integration, REST API development and automated testing in one repository.