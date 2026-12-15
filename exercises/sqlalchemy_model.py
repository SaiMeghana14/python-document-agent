import getpass

from sqlalchemy import URL, String, create_engine, select
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column


class Base(DeclarativeBase):
    pass

class Document(Base):
    __tablename__ = "documents"

    id: Mapped[int] = mapped_column(primary_key=True)
    filename: Mapped[str] = mapped_column(String(255))
    file_type: Mapped[str] = mapped_column(String(20))
    file_size: Mapped[int]
    status: Mapped[str] = mapped_column(String(30))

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
    with Session(engine) as session:
        statement = select(Document).where(
            Document.filename == "sqlalchemy_added.txt"
        )

        document = session.scalars(statement).first()

        if document:
            session.delete(document)
            session.commit()
            print("Document deleted successfully!")
        else:
            print("Document not found.")

except SQLAlchemyError as error:
    print("Database operation failed:", error)

finally:
    engine.dispose()