# Assignment Notes – Python Foundations and Document Tools

## 1. Assignment Information

- **Project:** Python Document Agent
- **Assignment:** Python Foundations and Document Tools
- **Project folder:** `D:\python-document-agent`
- **Development environment:** Windows and PowerShell
- **Python version:** 3.13.3
- **Database:** PostgreSQL 18
- **API framework:** FastAPI
- **ORM:** SQLAlchemy
- **Migration tool:** Alembic
- **Package manager:** uv
- **Version control:** Git and GitHub
- **Repository:** https://github.com/SaiMeghana14/python-document-agent

## 2. Project Setup

### Tools Used

| Tool | Purpose |
|---|---|
| Python 3.13.3 | Running the application and exercises |
| uv | Managing the virtual environment and dependencies |
| VS Code / text editor | Writing and editing Python files |
| PowerShell | Running commands |
| Git and GitHub | Version control and project hosting |
| PostgreSQL 18 | Storing document metadata |
| pgAdmin / PostgreSQL tools | Managing and inspecting databases |
| FastAPI | Creating REST API endpoints |
| Swagger UI | Testing API endpoints |
| Pytest | Automated testing |
| Ruff | Code quality and linting |

### Project Setup

The project dependencies were installed using:

```powershell
uv sync
```

This command synchronises the project's virtual environment with the dependencies declared in the project configuration.

The project uses a virtual environment to keep its dependencies separate from other Python projects.

### Running Python Commands

Python scripts are executed using:

```powershell
uv run python FILE_NAME.py
```

Tests are executed using:

```powershell
uv run python -m pytest -v
```

Ruff is executed using:

```powershell
uv run ruff check .
```

## 3. Application Design

### Why Are the Readers Separate from the CLI?

The command-line interface and document readers have different responsibilities.

- The CLI accepts user commands such as `import`, `list` and `inspect`.
- The readers handle the extraction of content from supported file formats.
- Keeping these responsibilities separate makes the application easier to understand, test and maintain.

For example, PDF reading logic does not need to be written inside the CLI command itself.

### What Is Stored in the Document Catalogue?

The document catalogue stores information about imported documents so that the application can find them again after restarting.

The document records include:

- Document ID.
- Original filename.
- File type.
- SHA-256 content hash.
- File size in bytes.
- Readable file size.
- Stored file path.
- Import status.
- Import timestamp.
- Page count where applicable.

Initially, the application used a JSON catalogue to store document metadata.

Later, PostgreSQL was introduced to store document records in a relational database.

### Where Are Accepted File Copies Stored?

Accepted documents are copied into the application's managed storage under:

```text
data/storage/
```

The original files inside `samples/input/` remain unchanged.

The original JSON catalogue was stored in:

```text
data/catalogue.json
```

The PostgreSQL implementation stores document metadata in the database instead of relying on the JSON catalogue as its primary storage.

### How Does Duplicate Detection Work?

The application calculates a SHA-256 hash from a document's contents.

It compares the calculated hash with hashes already stored in the catalogue or database.

- If the content has already been imported, the document is skipped as a duplicate.
- If the filename is the same but the content is different, the document is treated as a separate document.

Duplicate detection is based on file content rather than filename alone.

This helps prevent the same document from being imported multiple times under different filenames.

### How Does the Application Handle Unsupported Files?

The application checks the file type and uses the appropriate reader.

- TXT and Markdown files are read as text.
- CSV files are validated and read as tabular data.
- Text-based PDFs are processed using pypdf.
- PDFs without extractable text are skipped with a message explaining that OCR may be needed.
- PNG and JPEG images are reported as unsupported.

The importer continues processing other files instead of stopping the entire batch because of one unsupported file.

### How Is Input Path Safety Handled?

The importer resolves file paths and checks that the files being imported remain inside the selected input folder.

This helps prevent files outside the permitted folder from being imported through unsafe paths or symbolic links.

## 4. Sample Documents

The sample documents are stored in:

```text
samples/input/
```

The sample collection includes:

| File | Purpose |
|---|---|
| `company_policy.txt` | Tests importing a text file |
| `meeting_notes.md` | Tests importing a Markdown file |
| `expenses.csv` | Tests CSV reading and data handling |
| `employee_handbook.pdf` | Tests selectable-text PDF reading |
| `invoice_sample.pdf` | Tests another selectable-text PDF |
| `project_report.pdf` | Tests another selectable-text PDF |
| `simulated_scan.pdf` | Tests a PDF without extractable text |
| `boundary_test.png` | Tests unsupported image handling |

### Sample Provenance

The sample manifest is stored in:

```text
samples/manifest.csv
```

It records:

- Filename.
- Source or method of creation.
- Acquisition date.
- SHA-256 hash.

The original text and CSV samples were created by me. The additional PDFs were created using Microsoft Word, including a simulated scanned PDF. The PNG test image was created using Microsoft Paint.

The manifest contains the hashes for the sample files. I verified the SHA-256 hash of `meeting_notes.md` against its manifest entry.

## 5. Application Testing

The application was tested using the CLI and automated tests.

### Manual Testing

The following scenarios were checked:

| Scenario | Observed result |
|---|---|
| Import TXT, Markdown and CSV files | Supported files were imported |
| Import the same files again | Duplicate content was skipped |
| Import a file with the same name but different content | It was treated as a separate document |
| List imported documents | Document records were displayed |
| Inspect an imported document | Document details and content preview were displayed |
| Import selectable-text PDFs | PDF text was extracted and imported |
| Import an image-only PDF | It was skipped with an OCR-needed message |
| Import a PNG image | It was reported as unsupported |
| Import an unsupported file | The importer reported the issue and continued |

Additional boundary and symbolic-link scenarios were investigated. The automated symbolic-link tests were skipped in the Windows environment.

## 6. Python Exercises and Concepts Learned

### Functions and Programming Fundamentals

I practised writing functions, using parameters and return values, and organising code into smaller reusable parts.

I also worked with:

- Lists, dictionaries and sets.
- Positional and keyword arguments.
- `*args` and `**kwargs`.
- Mutable and immutable objects.
- Shallow copies and deep copies.
- Closures.
- Default arguments.

### Modules and Imports

I learned how to import code from other Python files and why the main guard is useful.

