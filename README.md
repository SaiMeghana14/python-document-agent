# Python Document Agent

A Python command-line application for importing, storing, listing and inspecting documents. This project was developed as part of the **Python Foundations and Document Tools internship assignment**.

The project also contains Python practice exercises covering programming fundamentals, object-oriented programming, file handling, data processing, database connectivity, migrations, logging, testing and debugging.

## 1. Features

The application supports:

- Importing `.txt`, `.md`, `.csv` and text-based `.pdf` files.
- Copying accepted documents into managed storage without changing the original files.
- Saving document information in a JSON catalogue.
- Generating a SHA-256 hash for each document to identify duplicate content.
- Skipping documents whose content has already been imported.
- Keeping files with the same name but different content as separate documents.
- Listing imported documents.
- Inspecting a document and viewing its extracted content.
- Providing an interactive menu for importing, listing and inspecting documents.
- Reporting unsupported image files.
- Detecting PDFs without extractable text and explaining that OCR may be required.
- Checking input paths to help prevent files outside the selected folder from being imported.
- Continuing batch imports when an individual file fails.

**Important:** Image OCR is not implemented. PNG, JPG and JPEG files are unsupported. A PDF must contain extractable text to be imported.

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
│   ├── create_pdf_samples.py
│   ├── data_tools.py
│   ├── debugger_practice.py
│   ├── decorator_practice.py
│   ├── exceptions_practice.py
│   ├── file_tools.py
│   ├── import_example.py
│   ├── imports_and_context.py
│   ├── interpreter_info.py
│   ├── logging_demo.py
│   ├── lookup_benchmark.py
│   ├── python_fundamentals.py
│   ├── postgres_connection.py
│   ├── sqlalchemy_connection.py
│   ├── sqlalchemy_model.py
│   ├── alembic_models.py
│   ├── storage_example.py
│   └── README.md
│
├── migrations/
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
│       ├── catalogue.py
│       ├── cli.py
│       ├── importer.py
│       ├── interactive.py
│       ├── models.py
│       └── readers.py
│
├── tests/
│   ├── conftest.py
│   ├── test_catalogue.py
│   ├── test_importer.py
│   ├── test_logging.py
│   └── test_readers.py
│
├── .gitignore
├── .python-version
├── alembic.ini
├── pyproject.toml
├── uv.lock
└── README.md
```

The application creates runtime files under `data/`, including the JSON catalogue and managed document storage. These generated files are local application data and are not intended to be committed to Git.

The `migrations/` folder contains Alembic migration environment files and database revision scripts.

## 3. Technologies Used

| Technology | Purpose |
|---|---|
| Python 3.13 | Main programming language |
| uv | Project and dependency management |
| pypdf | Reading text from PDF files |
| pandas | CSV cleaning and data analysis |
| NumPy | Array operations and broadcasting |
| pytest | Automated testing |
| Ruff | Code style and lint checks |
| mypy | Static type checking |
| hashlib | SHA-256 content hashing |
| pathlib | File and directory handling |
| argparse | Command-line argument handling |
| logging | Application log messages |
| PostgreSQL | Relational database |
| Psycopg | Connecting Python applications to PostgreSQL |
| SQLAlchemy | Database connectivity and ORM models |
| Alembic | Database schema migrations |

## 4. Setup on Windows

### Prerequisites

Install:

- Python 3.13
- uv
- PostgreSQL 18 (for database exercises)

Open PowerShell in the project folder:

```powershell
cd D:\python-document-agent
```

Install the project dependencies:

```powershell
uv sync
```

This creates or updates the project's virtual environment and installs the dependencies specified in `pyproject.toml` and `uv.lock`.

## 5. Running the Document Application

Run these commands from the project root.

### Display available commands

```powershell
uv run docagent --help
```

The command-line application provides three main commands: `import`, `list` and `inspect`.

### Import documents

```powershell
uv run docagent import samples/input
```

This reads supported files from the input folder, checks their contents and imports accepted documents into managed storage.

### List imported documents

```powershell
uv run docagent list
```

This displays documents saved in the catalogue, including their IDs and other available details.

### Inspect a document

Copy a document ID from the list command and use it here:

```powershell
uv run docagent inspect YOUR_DOCUMENT_ID
```

Replace `YOUR_DOCUMENT_ID` with an actual document ID.

The inspect command displays document details and a preview of its extracted content.

### Run the interactive application

```powershell
uv run python -m document_agent.interactive
```

The interactive application provides four menu options:

1. Import documents.
2. List saved documents.
3. Inspect a document's actual content.
4. Exit.

The menu brings the existing import, list and inspect functionality together in one interactive program.

### Display module help

```powershell
uv run python -m document_agent --help
```

## 6. Application Workflow

The document import process follows these steps:

1. The user selects an input folder.
2. The application checks whether the folder exists and is valid.
3. Supported files are identified.
4. The appropriate reader extracts the document content.
5. A SHA-256 hash is calculated to identify duplicate content.
6. Duplicate documents are skipped.
7. Accepted files are copied into managed storage.
8. Document details are saved in the JSON catalogue.
9. The user can list and inspect imported documents.

The application handles individual file errors so that one unsupported or invalid document does not stop the entire batch.

## 7. PostgreSQL and Database Exercises

The project includes separate exercises for learning relational databases and connecting Python applications to PostgreSQL.

### PostgreSQL

The database exercises cover:

- Creating databases and tables.
- Understanding rows, columns and data types.
- Primary keys and foreign keys.
- Constraints and NULL values.
- Inserting, retrieving, updating and deleting records.
- Filtering and sorting records.
- Joining related tables.
- Grouping records and using aggregate functions.

### Psycopg

The Psycopg exercise demonstrates:

- Connecting Python to PostgreSQL.
- Creating and using database cursors.
- Executing SQL statements.
- Using parameterised queries.
- Retrieving database records.
- Managing database connections.

Run the exercise:

```powershell
uv run python exercises/postgres_connection.py
```

### SQLAlchemy

The SQLAlchemy exercises demonstrate:

- Establishing database connections using SQLAlchemy.
- Understanding database engines.
- Creating ORM models using Python classes.
- Defining database columns and data types.
- Using primary keys and model metadata.

Run the connection exercise:

```powershell
uv run python exercises/sqlalchemy_connection.py
```

Run the model exercise:

```powershell
uv run python exercises/sqlalchemy_model.py
```

### Alembic

Alembic is used to practise database schema migrations with SQLAlchemy.

The migration exercises cover:

- Understanding migration revisions.
- Creating migration scripts.
- Applying database schema changes.
- Viewing migration history.
- Checking the current database revision.
- Reversing migrations.

The migration configuration is stored in `alembic.ini`, and migration scripts are maintained in `migrations/`.

Useful commands:

Check the current revision:

```powershell
uv run alembic current
```

View migration history:

```powershell
uv run alembic history
```

Create a migration:

```powershell
uv run alembic revision --autogenerate -m "describe schema change"
```

Apply migrations:

```powershell
uv run alembic upgrade head
```

Roll back one migration:

```powershell
uv run alembic downgrade -1
```

**Database configuration:** Keep database credentials in environment variables or a local `.env` file. Do not commit passwords or other secrets to Git.

## 8. Python Practice Exercises

The `exercises/` folder contains separate programs covering the Python concepts practised during the assignment.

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
- Decimal arithmetic and NumPy.
- Logging and debugging.
- PostgreSQL connectivity.
- SQLAlchemy models and Alembic migrations.

For the complete exercise list, explanations and commands, see [`exercises/README.md`](exercises/README.md).

For example:

```powershell
uv run python exercises/python_fundamentals.py
```

## 9. Sample Documents

The `samples/input/` folder contains documents used to test the application.

The samples include:

- Text and Markdown files.
- A CSV file containing duplicate data and missing values.
- Selectable-text PDF files.
- An image-only PDF.
- A PNG image used to test unsupported file handling.

The `samples/manifest.csv` file records each sample's filename, source, acquisition date and SHA-256 hash.

## 10. Running Tests and Code Checks

Run the automated test suite:

```powershell
uv run python -m pytest -v
```

Check code quality using Ruff:

```powershell
uv run python -m ruff check .
```

Check type annotations using mypy:

```powershell
uv run python -m mypy src
```

### Verified Results

The previously completed project checks reported:

- **pytest:** 21 passed, 2 skipped.
- **Ruff:** All checks passed.
- **mypy:** No issues found in 8 source files.

The two skipped tests were related to symbolic-link testing in the Windows environment.

These are the previously recorded results; run the commands again to verify the latest changes.

## 11. Known Limitations

- OCR is not implemented.
- Image files such as PNG, JPG and JPEG are unsupported.
- PDFs without extractable text cannot be imported.
- The application is designed as a local command-line document library; it is not a web application.
- The document catalogue uses local JSON storage rather than PostgreSQL.
- PostgreSQL, Psycopg, SQLAlchemy and Alembic are covered through separate database learning exercises.

## 12. Assignment Documentation

The assignment work log is maintained in [`docs/assignment-notes.md`](docs/assignment-notes.md).

It records:

- Development environment and setup.
- Application design and implementation.
- Python concepts and practice exercises.
- Database learning and migration practice.
- Testing results.
- Debugging experience.
- Issues encountered and lessons learned.

## 13. Project Purpose

This project was developed to practise Python programming fundamentals and apply them to a practical document-management application.

It combines file handling, modular programming, object-oriented concepts, error handling, data processing, automated testing and database learning in one repository.