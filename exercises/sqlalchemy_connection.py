import getpass

from sqlalchemy import URL, create_engine, text
from sqlalchemy.exc import SQLAlchemyError

password = getpass.getpass("Enter PostgreSQL password: ")
database_url = URL.create(
    drivername="postgresql+psycopg",
    username="postgres",
    password=password,
    host="localhost",
    port=5432,
    database="document_agent_db",
)
engine = create_engine(database_url)

try:
    with engine.connect() as connection:
        result = connection.execute(
            text("""
                SELECT id, filename, file_type, file_size, status
                FROM documents
            """)
        )

        records = result.fetchall()
        print("\nDocuments in PostgreSQL:")

        for record in records:
            print(record)

except SQLAlchemyError as error:
    print("Database connection failed:", error)

finally:
    engine.dispose()