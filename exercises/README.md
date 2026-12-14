# Python Exercises Guide

This folder contains individual Python programs created while completing the Python Foundations and Document Tools assignment.

Each program focuses on specific Python concepts, database operations, and practical exercises. These exercises helped build the foundation for developing the Python Document Agent application.

## 1. Running the Exercises

Run all commands from the project root folder.

```powershell
uv run python exercises/FILE_NAME.py
```

Replace `FILE_NAME.py` with the exercise file you want to run.

## 2. Exercise List

| Exercise file | Concepts covered | Command |
|---|---|---|
| `calculator.py` | Functions, conditions, parameters and return values | `uv run python exercises/calculator.py` |
| `file_tools.py` | pathlib, JSON, regular expressions, dates and Decimal | `uv run python exercises/file_tools.py` |
| `import_example.py` | Imports, modules and the main guard | `uv run python exercises/import_example.py` |
| `imports_and_context.py` | Generators, CSV reading and context managers | `uv run python exercises/imports_and_context.py` |
| `interpreter_info.py` | Python interpreter and virtual environment information | `uv run python exercises/interpreter_info.py` |
| `logging_demo.py` | Logging levels, exceptions and tracebacks | `uv run python exercises/logging_demo.py` |
| `lookup_benchmark.py` | Searching in lists, sets and dictionaries | `uv run python exercises/lookup_benchmark.py` |
| `python_fundamentals.py` | Mutable objects, copying, closures, classes, dataclasses and decorators | `uv run python exercises/python_fundamentals.py` |
| `storage_example.py` | File storage and pathlib operations | `uv run python exercises/storage_example.py` |
| `data_tools.py` | pandas, CSV cleaning, Decimal, joins and NumPy | `uv run python exercises/data_tools.py` |
| `create_pdf_samples.py` | Creating sample PDF documents for testing | `uv run python exercises/create_pdf_samples.py` |
| `debugger_practice.py` | Debugging, breakpoints and inspecting variables | `uv run python exercises/debugger_practice.py` |
| `exceptions_practice.py` | try, except, else, finally, raising exceptions and handling errors | `uv run python exercises/exceptions_practice.py` |
| `decorator_practice.py` | Function decorators, wrappers, timing decorators and type hints | `uv run python exercises/decorator_practice.py` |
| `postgres_connection.py` | PostgreSQL connection using Psycopg, cursors and SQL queries | `uv run python exercises/postgres_connection.py` |
| `sqlalchemy_connection.py` | Connecting to a database using SQLAlchemy | `uv run python exercises/sqlalchemy_connection.py` |
| `sqlalchemy_model.py` | SQLAlchemy models, columns and table structure | `uv run python exercises/sqlalchemy_model.py` |
| `alembic_models.py` | Database models used for Alembic migration practice | `uv run python exercises/alembic_models.py` |

## 3. Important Python Concepts Learned

### Python Fundamentals

- Functions divide a program into smaller reusable parts.
- Parameters allow functions to receive information, while return values send results back.
- Positional and keyword arguments provide different ways to pass values.
- `*args` accepts multiple positional arguments as a tuple.
- `**kwargs` accepts multiple keyword arguments as a dictionary.
- Local variables belong to a function, while global variables are defined outside functions.
- Closures allow an inner function to remember variables from its enclosing function.
- Mutable default arguments can retain values between function calls. Using `None` as the default avoids this common problem.
- Lists, dictionaries and sets store collections of values.
- Mutable objects can be changed after creation.
- A shallow copy shares nested objects, while a deep copy creates independent nested copies.

### Classes and Object-Oriented Programming

- Classes act as blueprints for creating objects.
- Objects are instances of classes.
- Attributes store information about objects.
- Methods define the behaviour of objects.
- Instance methods work with object data.
- Class methods work with the class itself.
- Static methods are utility functions associated with a class.
- Dataclasses make it easier to create classes mainly used for storing data.
- Type hints help communicate the expected types of function parameters and return values.

### Modules and Imports

- Modules allow code to be organised across multiple Python files.
- Imports make functions and classes available in other modules.
- The `if __name__ == "__main__":` guard prevents script-only code from running when a module is imported.
- Circular imports happen when modules depend on each other in a way that creates an import cycle.
- Naming a file after a standard-library module can cause module-shadowing problems.
- Separating application responsibilities into modules makes code easier to maintain.

### Functions and Decorators

- Functions can accept default arguments.
- Functions can return values and other functions.
- Decorators add behaviour to existing functions without changing their main logic.
- Wrapper functions can accept `*args` and `**kwargs` to support different function arguments.
- A timing decorator can measure how long a function takes to execute.
- Type hints improve code readability but do not automatically enforce types at runtime.

### Exception Handling

- `try` contains code that might raise an exception.
- `except` handles errors.
- `else` runs when no exception occurs.
- `finally` runs whether an exception occurs or not.
- `raise` is used to generate an exception deliberately.
- Exception chaining with `raise ... from` preserves the original cause of an error.
- Handling errors for individual files allows batch processing to continue when one file fails.

### File Handling and Generators

- `pathlib` provides convenient ways to work with file paths.
- JSON can store structured information.
- CSV files can be read and processed using Python's CSV module or pandas.
- Context managers help manage resources such as open files.
- The `with` statement automatically handles resource cleanup.
- Generators produce values one at a time instead of creating an entire collection at once.
- The `yield` keyword pauses a function and returns a value while preserving its execution state.

### Data Processing

- pandas is useful for cleaning and analysing tabular data.
- Missing values need to be handled carefully.
- Employee IDs should be treated as text when leading zeros are important.
- `Decimal` is useful when accurate decimal arithmetic is required, especially for money.
- Joins combine data from different tables. Duplicate keys can cause unexpected row multiplication.
- NumPy arrays have shapes and data types.
- Broadcasting allows compatible NumPy arrays to work together without manually repeating values.

### Logging and Debugging

- Logging records application events at different levels.
- INFO messages describe normal application activity.
- WARNING messages indicate something unexpected that does not necessarily stop execution.
- ERROR messages report failures.
- A debugger allows a program to be paused and inspected.
- Variables can be inspected while stepping through code to understand where a problem occurs.

## 4. PostgreSQL and Database Concepts

### PostgreSQL Basics

- PostgreSQL is a relational database management system.
- A database contains tables.
- Tables contain rows and columns.
- Data types define the kind of values a column can store.
- Primary keys uniquely identify rows.
- Foreign keys establish relationships between tables.
- Constraints help maintain valid and consistent data.
- `NULL` represents a missing or unknown value.

### SQL Operations

The following SQL operations were practised:

- `CREATE` – create databases and tables.
- `INSERT` – add new records.
- `SELECT` – retrieve records.
- `WHERE` – filter records.
- `UPDATE` – modify existing records.
- `DELETE` – remove records.
- `JOIN` – combine related tables.
- `GROUP BY` – group records for calculations.
- Aggregate functions such as `COUNT`, `SUM` and `AVG`.

### Psycopg

- Psycopg connects Python applications to PostgreSQL.
- A connection establishes communication with the database.
- A cursor executes SQL statements.
- `execute()` runs SQL queries.
- `fetchone()` retrieves one row.
- `fetchall()` retrieves all returned rows.
- Parameterised queries safely pass values into SQL statements.
- Connections and cursors should be closed after use.

Example of a parameterised query:

```python
cursor.execute(
    "SELECT * FROM documents WHERE filename = %s",
    ("company_policy.txt",)
)
```

### Transactions

- A transaction groups database operations into one unit of work.
- `commit()` saves changes permanently.
- `rollback()` cancels uncommitted changes.
- Related database operations can be placed in one transaction.
- If an operation fails, rollback helps prevent partial updates.
- Psycopg connection context managers can commit on successful completion and roll back when an exception occurs.

## 5. SQLAlchemy and Alembic

### SQLAlchemy

- SQLAlchemy is a Python library used to work with relational databases.
- An engine manages database connectivity.
- A database URL contains the connection information.
- ORM stands for Object Relational Mapper.
- ORM models represent database tables using Python classes.
- Columns define the fields in a table.
- Data types define the kind of values stored in columns.
- A primary key uniquely identifies a record.
- A session is used to interact with database records and manage changes.

### Alembic

- Alembic is a database migration tool commonly used with SQLAlchemy.
- Migrations track changes to database structure.
- A migration revision records a database schema change.
- `upgrade` applies migrations.
- `downgrade` reverses a migration.
- `current` displays the current database revision.
- `history` displays the migration history.
- Autogenerate can compare SQLAlchemy model metadata with the database schema to help create migration scripts.
- Generated migration scripts should be reviewed before applying them.

### Important Alembic Commands

Run these commands from the project root.

Check the current migration revision:

```powershell
uv run alembic current
```

View migration history:

```powershell
uv run alembic history
```

Create a migration automatically from model changes:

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

**Migration configuration:**

The project maintains separate migration configurations:

- `alembic.ini` and `migrations/` are used for the standalone Alembic practice exercises.
- `document_alembic.ini` and `document_migrations/` are used for the Python Document Agent application's database migrations.

Keeping them separate prevents the exercise migrations from interfering with the application database schema.

## 6. What to Observe When Running Exercises

| Exercise | What to observe |
|---|---|
| `python_fundamentals.py` | A new list is created for a later function call. Compare how shallow and deep copies behave with nested lists. |
| `imports_and_context.py` | Observe how the generator yields rows one at a time and how the context manager handles the file. |
| `exceptions_practice.py` | Observe how different exceptions are handled and how processing continues after an individual file fails. |
| `decorator_practice.py` | Observe how a decorator wraps a function and measures its execution time. |
| `data_tools.py` | The original CSV remains unchanged. The cleaned output removes duplicate rows, preserves leading zeros in employee IDs and handles missing values. |
| `lookup_benchmark.py` | Compare list, set and dictionary lookup times for different collection sizes. The exact timings depend on the computer. |
| `logging_demo.py` | Observe INFO and WARNING messages and the traceback displayed by the error example. |
| `debugger_practice.py` | Use the debugger to inspect variables and identify the incorrect calculation. |
| `postgres_connection.py` | Observe how Python connects to PostgreSQL and executes SQL statements using a cursor. |
| `sqlalchemy_connection.py` | Observe how SQLAlchemy establishes a database connection. |
| `sqlalchemy_model.py` | Observe how Python classes and columns represent database tables. |
| `alembic_models.py` | Observe the model definitions used for migration practice. |
| `create_pdf_samples.py` | Observe how sample PDF files are generated for document import and testing. |

## 7. Running the Data Exercise

```powershell
uv run python exercises/data_tools.py
```

The exercise reads the sample expenses CSV and demonstrates data cleaning and analysis.

The cleaned CSV is saved separately under `data/`. The original sample file is not overwritten.

The exercise also demonstrates:

- Reading CSV data using Python and pandas.
- Handling missing values.
- Preserving employee IDs with leading zeros.
- Calculating totals using `Decimal`.
- Comparing results from Python and pandas.
- Joining related tables.
- Working with NumPy arrays and broadcasting.

## 8. Running the Logging Exercise

```powershell
uv run python exercises/logging_demo.py
```

This demonstrates logging messages at different levels and how an exception traceback can be recorded.

The logging test can be run separately:

```powershell
uv run python -m pytest tests/test_logging.py -v
```

## 9. Running the Debugger Exercise

```powershell
uv run python exercises/debugger_practice.py
```

The exercise contains an intentional calculation mistake. During the debugging practice, a breakpoint was used to pause execution and inspect variables.

The breakpoint was removed after the debugging exercise so that Ruff would not report a leftover debugging statement.

## 10. Running the PostgreSQL and SQLAlchemy Exercises

Make sure the PostgreSQL server is running and the database connection settings are configured correctly.

Run the Psycopg exercise:

```powershell
uv run python exercises/postgres_connection.py
```

Run the SQLAlchemy connection exercise:

```powershell
uv run python exercises/sqlalchemy_connection.py
```

Run the SQLAlchemy model exercise:

```powershell
uv run python exercises/sqlalchemy_model.py
```

Run the Alembic model exercise:

```powershell
uv run python exercises/alembic_models.py
```

Keep database credentials in environment variables or a local `.env` file. Do not commit passwords or other secrets to Git.

## 11. Python Document Agent Application

The exercises provide the foundation for the Python Document Agent application developed as part of the assignment.

The application brings together several of the concepts practised above:

- Python modules and functions for organising application logic.
- Classes and dataclasses for representing document information.
- File handling and pathlib for managing imported documents.
- Exception handling for managing invalid files and import failures.
- SHA256 hashing for identifying duplicate documents.
- PostgreSQL for storing document metadata.
- Psycopg and SQLAlchemy for database connectivity and ORM operations.
- Alembic for managing database schema migrations.
- FastAPI for exposing document operations through REST API endpoints.
- Pydantic models for validating and structuring API responses.
- Pytest for testing application functionality.

The application provides document import, listing, inspection, database storage and API access.

### Running the FastAPI application

Run the following command from the project root:

```powershell
uv run uvicorn document_agent.api:app --reload
```

Open the Swagger documentation in a browser:

```text
http://127.0.0.1:8000/docs
```

The API supports:

- `GET /` – check the API.
- `GET /documents` – retrieve imported documents.
- `GET /documents/{document_id}` – retrieve an individual document.
- `POST /documents` – upload a document.

## 12. Recording Exercise Observations

After running each exercise, record:

1. The command used.
2. The important output you observed.
3. The concept demonstrated.
4. Any issue you encountered and how you resolved it.

Use your actual output and experience. Benchmark timings may differ between computers, so do not copy timings as fixed expected results.

## 13. Running the Project Tests

Run the complete test suite from the project root:

```powershell
uv run python -m pytest -v
```

Run Ruff to check code quality:

```powershell
uv run ruff check .
```

These checks help identify failing tests and common code-quality issues before committing changes to the repository.

## 14. Important Development Practices

- Use a virtual environment to manage project dependencies.
- Use `uv` to run Python scripts and project tools.
- Keep database credentials in `.env`.
- Add `.env` to `.gitignore`.
- Maintain `.env.example` with placeholder values.
- Use parameterised SQL queries instead of directly inserting user input into SQL statements.
- Use transactions when multiple database operations depend on one another.
- Use migrations to manage database schema changes.
- Write tests for important functionality.
- Run Ruff before committing code.
- Keep commits focused on related changes.
- Update documentation whenever application functionality changes.

---

**End of Python Exercises Guide**