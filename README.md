# Python Document Agent

A Python-based document management application that allows users to upload, store, process, list, preview and inspect documents through a command-line interface, REST API and Streamlit web interface.

The application uses **FastAPI** for backend APIs, **PostgreSQL** for persistent data storage, **SQLAlchemy** for database operations, **Alembic** for database migrations and **Streamlit** for the user interface.

It supports TXT, Markdown, CSV, PDF and image files (PNG, JPG and JPEG), with SHA-256 duplicate detection, JWT authentication, page-by-page PDF text extraction, OCR for scanned PDF pages and standalone images, document processing statuses and retry functionality.

---

## 1. Features

### Document Management
- Import and upload TXT, MD, CSV, PDF, PNG, JPG and JPEG files.
- Store uploaded files in managed storage.
- Generate SHA-256 hashes to identify duplicate content.
- Prevent duplicate document uploads.
- Allow files with the same name but different contents.
- List, inspect and retrieve documents.
- Delete documents.
- Preserve document files and metadata across application restarts.

### User Authentication and Security
- User registration.
- User login.
- JWT-based authentication.
- Password hashing.
- Protected document endpoints.
- Document ownership enforcement.
- Users can access and manage only their own documents.

### PDF Text Extraction and OCR
- Extract PDF text page by page using PyPDF.
- Use Tesseract OCR when a PDF page has no directly extractable text.
- Support regular text-based PDFs.
- Support scanned PDFs.
- Support mixed PDFs containing both text-based and scanned pages.
- Record whether OCR was used for each page.
- Treat TXT and Markdown files as one logical page for extracted-text storage.

### Image OCR
- Support standalone PNG, JPG and JPEG image uploads.
- Extract printed text from images using Tesseract OCR.
- Convert images to grayscale before OCR.
- Resize images to improve text visibility.
- Apply noise removal using median blur.
- Apply Otsu's thresholding to improve text and background separation.
- Use OCR confidence scores to validate detected words.
- Reject the entire OCR result when a detected word has a confidence score below the configured threshold of 60.
- Return a processing error when no acceptable text is detected.
- Store successfully extracted image text as one logical page.
- Record OCR usage as true for image extraction.

### Database Storage
- Store document metadata in PostgreSQL.
- Store extracted page text in a separate database table.
- Store page numbers and OCR usage information.
- Maintain relationships between users, documents and document pages.
- Manage database schema changes using Alembic.

### Document Processing
- Maintain document statuses:
  - `queued`
  - `processing`
  - `completed`
  - `failed`
- Update document status during processing.
- Retain failed document records where possible.
- Allow users to retry failed document processing.
- Validate document ownership before retrying.
- Collect processing error messages and return meaningful error responses.
- Handle OCR failures and unexpected processing errors.

### Streamlit User Interface
- Login and logout.
- Upload supported documents and images.
- View uploaded documents.
- Display document metadata and processing status.
- Preview extracted document content.
- View extracted text page by page.
- Display the extraction method (direct text extraction or OCR).
- Display upload and processing errors.
- Delete documents.
- Retry failed document processing.

### Additional Features
- Interactive command-line interface.
- JSON catalogue support for applicable workflows.
- Input file validation.
- Unsupported file detection.
- Error handling and storage cleanup after database failures.
- Automated testing using Pytest.
- Code-quality checks using Ruff.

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
│       ├── security.py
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
├── app.py
├── document_alembic.ini
├── pyproject.toml
├── README.md
└── uv.lock
```

---

## 3. Technologies Used

| Technology | Purpose |
|---|---|
| Python 3.13 | Main programming language |
| uv | Project and dependency management |
| PostgreSQL | Persistent database |
| Psycopg | PostgreSQL database driver |
| SQLAlchemy | Database connectivity and ORM |
| Alembic | Database schema migrations |
| FastAPI | REST API development |
| Pydantic | Request and response validation |
| Uvicorn | Running the API server |
| Streamlit | Web-based user interface |
| Requests | Communication between Streamlit and FastAPI |
| PyJWT | JWT authentication |
| pwdlib | Password hashing |
| pypdf | PDF text extraction |
| PyMuPDF | Rendering PDF pages for OCR |
| pytesseract | OCR integration |
| Tesseract OCR | Text recognition from scanned pages and images |
| Pillow | Image handling and conversion |
| OpenCV | Image preprocessing |
| NumPy | Image and array operations |
| pandas | CSV processing and data analysis |
| python-dotenv | Environment variable management |
| pytest | Automated testing |
| Ruff | Code-quality and lint checks |
| mypy | Static type checking |
| hashlib | SHA-256 content hashing |
| pathlib | File and directory handling |

---

## 4. Setup on Windows

### Prerequisites

Install the following:

- Python 3.13
- uv
- PostgreSQL 18
- Tesseract OCR

### Clone or Navigate to the Project

Open PowerShell:

```powershell
cd D:\python-document-agent
```

### Install Dependencies

```powershell
uv sync
```

This installs the dependencies specified in `pyproject.toml` and `uv.lock` and prepares the virtual environment.

### Configure PostgreSQL

Create two databases:

- `document_agent_dev`
- `document_agent_test`

Create a `.env` file in the project root.

Add the following configuration:

```env
DATABASE_URL=postgresql+psycopg://username:password@localhost:5432/document_agent_dev
TEST_DATABASE_URL=postgresql+psycopg://username:password@localhost:5432/document_agent_test
SECRET_KEY=your-secret-key
TESSERACT_CMD=C:\Path\To\tesseract.exe
```

Replace the database username, password, secret key and Tesseract executable path with your local values.

**Important:**
- Never commit `.env` to Git.
- Use `.env.example` as a template.
- Keep database credentials and JWT secrets private.
- Tesseract must be installed separately; installing `pytesseract` alone is not sufficient.

### Configure Tesseract OCR

Install Tesseract OCR and locate its executable.

Set the executable path in `.env`:

```env
TESSERACT_CMD=C:\Path\To\tesseract.exe
```

The application uses this path to communicate with the Tesseract OCR engine.

### Run Database Migrations

Apply all database migrations:

```powershell
uv run alembic -c document_alembic.ini upgrade head
```

This creates or updates the required database tables.

---

## 5. Database Design

The application uses PostgreSQL to store user information, document metadata and extracted page content.

### Users Table

Stores registered user information.

Important fields:

- User ID
- Email
- Hashed password
- Created timestamp

### Documents Table

Stores document metadata.

Important fields:

- Document ID
- User ID
- Original filename
- File type
- SHA-256 hash
- File size
- Stored file path
- Processing status
- Import timestamp
- Page count

### Document Pages Table

Stores extracted content for individual document pages.

Important fields:

- Page record ID
- Document ID
- Page number
- Extracted text
- OCR usage flag

The `document_id` field connects each page to its corresponding document.

A unique constraint prevents duplicate page numbers for the same document.

---

## 6. Running the Application

Activate the virtual environment:

```powershell
.\.venv\Scripts\Activate.ps1
```

### A. Run the FastAPI Backend

```powershell
python -m uvicorn document_agent.api:app --reload
```

The API runs at:

`http://127.0.0.1:8000`

### B. Open Swagger UI

Visit:

`http://127.0.0.1:8000/docs`

Swagger UI allows you to register users, log in, upload documents and test API endpoints.

### C. Run the Streamlit Frontend

Open another PowerShell terminal, navigate to the project directory and activate the virtual environment.

Run:

```powershell
python -m streamlit run app.py
```

The Streamlit application is available at:

`http://localhost:8501`

The frontend communicates with the FastAPI backend using HTTP requests.

**Important:** Start the FastAPI server before using the Streamlit application.

---

## 7. API Endpoints

The FastAPI backend provides the following endpoints.

### Authentication

| HTTP Method | Endpoint | Description |
|---|---|---|
| POST | `/register` | Register a new user |
| POST | `/login` | Authenticate and obtain a JWT |
| GET | `/users/me` | Retrieve the authenticated user's information |

### Document Management

| HTTP Method | Endpoint | Description |
|---|---|---|
| GET | `/` | Check API status |
| POST | `/documents` | Upload a document |
| GET | `/documents` | List the authenticated user's documents |
| GET | `/documents/{document_id}` | Retrieve document details and preview |
| GET | `/documents/{document_id}/pages` | Retrieve extracted page text |
| POST | `/documents/{document_id}/retry` | Retry a failed document |
| DELETE | `/documents/{document_id}` | Delete a document |

### Example API Workflow

1. Register a user using `/register`.
2. Log in using `/login`.
3. Copy the returned access token.
4. Authorize requests using the Bearer token in Swagger UI.
5. Upload a document using `/documents`.
6. Retrieve the document ID from the response.
7. List documents using `/documents`.
8. Retrieve document details using its ID.
9. Retrieve extracted page text using the pages endpoint.

### Common HTTP Status Codes

| Status Code | Description |
|---|---|
| 200 | Request successful |
| 201 | Resource created, where applicable |
| 400 | Invalid request or unsupported file |
| 401 | Authentication required or invalid token |
| 403 | Access forbidden |
| 404 | Document or resource not found |
| 409 | Duplicate document or conflicting operation |
| 422 | Request validation or document processing failed |
| 500 | Internal processing or server error |

All protected document endpoints enforce user authentication and ownership checks.

---

## 8. Document Processing Workflow

The document processing workflow follows these steps:

1. A registered user logs in.
2. The user uploads a supported document or image.
3. The application validates the filename and file extension.
4. The file is copied into managed storage.
5. A SHA-256 hash is generated to identify duplicate content.
6. Duplicate documents are rejected.
7. A document record is created in PostgreSQL with a queued status.
8. The document status changes to processing.
9. The appropriate reader extracts the document content.
10. Extracted page information is saved in PostgreSQL.
11. The page count is updated.
12. The document status changes to completed.
13. If processing fails, the document is marked as failed where a document record exists.
14. Processing errors are collected and returned to the application.
15. Failed documents can be retried through the API or Streamlit interface.

The processing and retry workflow is executed through the application. It does not currently require a separate Celery or Redis worker service.

---

## 9. Text Extraction and OCR

The application supports different document-reading methods depending on the file type.

### TXT and Markdown Files

- Reads content using UTF-8 encoding.
- Stores the entire content as one logical page.
- Uses direct text extraction.
- Does not require OCR.

### CSV Files

- Reads CSV rows using Python's CSV reader.
- Validates the header and row structure.
- Provides a text preview of the CSV contents.
- Stores extracted CSV content as one logical page.

### Regular PDFs

The application uses `pypdf` to extract text directly from each PDF page.

- Processes pages individually.
- Stores extracted text.
- Marks OCR usage as false when direct extraction succeeds.

### Scanned PDFs

Scanned PDFs contain page images instead of selectable text.

The application uses:

1. PyMuPDF to render PDF pages as images.
2. Pillow to handle the rendered images.
3. Tesseract OCR through pytesseract to recognize text.

The extracted text is saved in PostgreSQL, and the OCR usage flag is set to true.

### Mixed PDFs

A mixed PDF may contain both selectable-text pages and scanned pages.

The application checks each page individually:

- Uses direct text extraction when available.
- Uses OCR when direct text extraction returns no text.
- Stores the extraction method separately for each page.

### Standalone Image Files

The application supports PNG, JPG and JPEG image uploads.

The image reader uses OpenCV and Tesseract to extract printed text.

The image processing workflow is:

1. Open the uploaded image using OpenCV.
2. Convert the image from BGR colour format to grayscale.
3. Resize the grayscale image by a factor of two in both width and height.
4. Use cubic interpolation (`cv2.INTER_CUBIC`) during resizing.
5. Apply median blur to reduce image noise.
6. Apply Otsu's thresholding to separate text from the background.
7. Convert the processed image into a Pillow image.
8. Send the image to Tesseract using `pytesseract.image_to_data()`.
9. Retrieve detected words and their confidence scores.
10. Validate the OCR result before accepting it.

### Image Preprocessing

The application performs several preprocessing operations to improve OCR input quality.

**Grayscale conversion**

The image is converted into grayscale using:

```python
gray_image = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
```

This removes unnecessary colour information and represents the image using shades of grey. It simplifies the image for text recognition.

**Image resizing**

The grayscale image is enlarged using:

```python
gray_image = cv2.resize(
    gray_image,
    None,
    fx=2,
    fy=2,
    interpolation=cv2.INTER_CUBIC,
)
```

The width and height are doubled. Cubic interpolation calculates additional pixel values during resizing. This can help improve the visibility of smaller characters.

**Noise removal**

Median blur is applied using:

```python
denoised_image = cv2.medianBlur(gray_image, 3)
```

This helps reduce small unwanted variations and noise while retaining character edges.

**Thresholding**

Otsu's thresholding is applied using:

```python
processed_image = cv2.threshold(
    denoised_image,
    0,
    255,
    cv2.THRESH_BINARY + cv2.THRESH_OTSU,
)[1]
```

This converts the grayscale image into a binary black-and-white image. Otsu's method automatically selects a threshold based on the image's intensity distribution.

### OCR Confidence Checking

The application uses Tesseract's `image_to_data()` function to obtain detected words and their confidence scores.

The current confidence threshold is 60.

- Words with confidence scores below 60 cause the entire OCR result to be rejected.
- If all detected non-empty words meet the threshold, the detected text is accepted.
- If no acceptable text is detected, the image reader returns an empty result.
- The existing no-extractable-text handling then marks the document as failed.

This approach prevents the application from silently discarding low-confidence words and accepting only the remaining partial text.

**Important limitation:** OCR confidence is not a guarantee of correctness or completeness. Tesseract may miss words entirely or assign high confidence to incorrectly recognised characters. The confidence check therefore reduces some unreliable results but cannot guarantee that every word in the original image has been extracted correctly.

The current image OCR implementation is intended primarily for printed text. Handwriting recognition is not specifically implemented, and handwritten text may be rejected or incorrectly recognised.

### OCR Error Handling

The application handles different OCR-related errors.

- Tesseract executable not found.
- Tesseract processing errors.
- Images that cannot be opened.
- Images with no acceptable detected text.
- PDF pages with no extractable text after OCR.

The importer collects processing error messages. The API returns a document processing error response, and the Streamlit interface displays the error information to the user.

### Table Extraction

Text-based PDF tables can be extracted as text, and their row information may remain readable.

However, the application does not currently implement dedicated table-structure extraction into CSV or Excel.

OCR may recognize text inside scanned tables, but preserving their original row and column structure is not guaranteed.

---

## 10. Document Processing Statuses and Retry

Each document has a processing status.

| Status | Meaning |
|---|---|
| queued | Document is waiting to be processed |
| processing | Document extraction is in progress |
| completed | Document processing succeeded |
| failed | Document processing encountered an error |

### Retry Functionality

Users can retry documents whose processing status is failed.

The retry endpoint:

- Checks document ownership.
- Verifies that the document is eligible for retry.
- Checks whether the stored file exists.
- Reprocesses the document.
- Updates its page content and page count.
- Updates its status to completed or failed.

Completed documents cannot be retried through this endpoint.

---

## 11. CLI Application

The project also retains its command-line interface.

Display available commands:

```powershell
uv run docagent --help
```

### Import Documents

```powershell
uv run docagent import samples/input
```

### List Documents

```powershell
uv run docagent list
```

### Inspect a Document

```powershell
uv run docagent inspect YOUR_DOCUMENT_ID
```

Replace `YOUR_DOCUMENT_ID` with an actual document ID.

### Run the Interactive Application

```powershell
uv run python -m document_agent.interactive
```

The interactive application provides four options:

1. Import documents.
2. List saved documents.
3. Inspect a document.
4. Exit.

---

## 12. Alembic Database Migrations

Alembic manages database schema changes.

Migration configuration is stored in `document_alembic.ini`, and migration scripts are maintained in `document_migrations/`.

### Check Current Revision

```powershell
uv run alembic -c document_alembic.ini current
```

### View Migration History

```powershell
uv run alembic -c document_alembic.ini history
```

### Create a New Migration

```powershell
uv run alembic -c document_alembic.ini revision --autogenerate -m "describe schema change"
```

### Apply Migrations

```powershell
uv run alembic -c document_alembic.ini upgrade head
```

### Roll Back One Migration

```powershell
uv run alembic -c document_alembic.ini downgrade -1
```

Always review autogenerated migration scripts before applying them.

---

## 13. Testing and Code Quality

The project includes automated tests using Pytest.

### Run All Tests

```powershell
python -m pytest -v
```

### Run Ruff

```powershell
ruff check .
```

### Run Tests for Specific Modules

```powershell
python -m pytest tests/test_readers.py -v
```

```powershell
python -m pytest tests/test_importer.py -v
```

```powershell
python -m pytest tests/test_api.py -v
```

### Areas Covered by Testing

- Reading TXT, Markdown, CSV and PDF files.
- Direct PDF text extraction.
- OCR for scanned PDF pages.
- Mixed PDF extraction.
- Standalone image reading.
- Image preprocessing.
- Image OCR and confidence checking.
- Invalid image handling.
- OCR processing errors.
- Document importing and duplicate detection.
- Database operations.
- Page-level text storage.
- Processing status updates.
- Document retry functionality.
- User registration and authentication.
- Document ownership and access restrictions.
- Document uploads and retrieval.
- Document deletion.
- Missing stored files.
- Database write failures and storage cleanup.

Run the full test suite and Ruff checks after making changes to verify that existing functionality remains intact.

---

## 14. Known Limitations

- OCR accuracy depends on image quality, resolution, text clarity, font style and document layout.
- Image confidence checking cannot guarantee that all original words have been detected or correctly recognised.
- Handwriting recognition is not specifically implemented.
- Low-confidence OCR results are rejected, which can also reject some genuine printed text.
- Complex table layouts may not retain their original row and column structure.
- Dedicated structured table extraction into CSV or Excel is not implemented.
- Document processing currently runs through the application workflow rather than a separate background worker system.
- The application is configured for local development and is not yet production-hardened.
- A PDF viewer for displaying the original PDF visually is not currently part of the Streamlit interface.

---

## 15. Python Practice Exercises

The `exercises/` directory contains separate programs covering Python concepts practised during the assignment.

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
- CSV processing.
- Logging and debugging.
- PostgreSQL connectivity.
- SQLAlchemy models and Alembic migrations.

For the complete exercise list and commands, see [`exercises/README.md`](exercises/README.md).

---

## 16. Sample Documents

The `samples/input/` directory contains documents used for testing.

Sample documents can include:

- Text files.
- Markdown files.
- CSV files.
- Selectable-text PDFs.
- Scanned PDFs.
- Mixed PDFs.

Standalone PNG, JPG and JPEG images can also be uploaded through the Streamlit interface or FastAPI Swagger UI for image OCR testing.

These files help test document importing, extraction, OCR and error handling.

Additional test documents can be uploaded through the Streamlit interface or FastAPI Swagger UI.

---

## 17. Assignment Documentation

The assignment work log is maintained in [`docs/assignment-notes.md`](docs/assignment-notes.md).

It records:

- Development environment and setup.
- Application design and implementation.
- Python concepts and practice exercises.
- Database integration and migration practice.
- PDF extraction and OCR implementation.
- Image preprocessing and OCR.
- Authentication and ownership.
- Processing statuses and retry functionality.
- Testing and debugging.
- Challenges encountered and lessons learned.

---

## 18. Project Outcome

The Python Document Agent brings together Python programming, file handling, database management, backend API development, authentication, PDF text extraction, image OCR, document processing and frontend integration.

The completed application supports:

- Secure document management through user authentication.
- Persistent storage using PostgreSQL.
- PDF text extraction and OCR.
- Standalone image OCR for PNG, JPG and JPEG files.
- Image preprocessing to improve OCR input quality.
- OCR confidence checking and processing error handling.
- Page-level extracted-text storage.
- Document processing statuses and retry functionality.
- A Streamlit frontend integrated with FastAPI.
- Automated tests and code-quality checks.

The project provided practical experience in developing and integrating the components of a complete Python-based document management application.