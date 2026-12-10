import argparse
from pathlib import Path

from document_agent.db_catalogue import load_documents
from document_agent.importer import import_folder
from document_agent.readers import (
    NoExtractableTextError,
    UnsupportedFileError,
    read_document,
)
from document_agent.storage import STORAGE_DIR


def get_database_records() -> list[dict]:
    documents = load_documents()

    return [
        {
            "id": document.id,
            "original_name": document.original_name,
            "file_type": document.file_type,
            "sha256": document.sha256,
            "size_bytes": document.size_bytes,
            "size_readable": document.size_readable,
            "stored_path": document.stored_path,
            "status": document.status,
            "imported_at": document.imported_at,
            "page_count": document.page_count,
        }
        for document in documents
    ]

def show_documents(records: list[dict]) -> None:
    if not records:
        print("No documents found. Import a folder first.")
        return

    print(f"{'ID':<36} {'NAME':<28} {'TYPE':<8} {'SIZE':>10}  STATUS")
    print("-" * 100)
    for record in records:
        size_display = record.get("size_readable") or f"{record['size_bytes']} B"
        print(
            f"{record['id']:<36} "
            f"{record['original_name'][:27]:<28} "
            f"{record['file_type']:<8} "
            f"{size_display:>10}  "
            f"{record['status']}"
        )

def inspect_document(document_id: str, records: list[dict]) -> None:
    document = next((item for item in records if item.get("id") == document_id), None)
    if document is None:
        print(f"Document not found: {document_id}")
        return

    print("Document details")
    print("-" * 40)
    for field in (
        "id", "original_name", "file_type", "sha256", "size_bytes",
        "page_count", "status", "imported_at", "stored_path",
    ):
        print(f"{field.replace('_', ' ').title()}: {document.get(field)}")

    stored_path = Path(document["stored_path"]).resolve()
    storage_root = STORAGE_DIR.resolve()
    if not stored_path.is_relative_to(storage_root) or not stored_path.is_file():
        print("\nStored document file not found or path is unsafe.")
        return

    print("\nContent preview")
    print("-" * 40)

    try:
        result = read_document(stored_path)

        if result.page_texts is not None:
            for page_number, page_text in enumerate(
                result.page_texts, start=1
            ):
                print(f"\nPage {page_number}:")
                print(page_text[:1000] or "(No text on this page)")

                if len(page_text) > 1000:
                    print("Page preview truncated.")

        else:
            if result.csv_headers:
                print("CSV headers:", ", ".join(result.csv_headers))
                print("CSV rows:")

            print(result.text[:1000] or "(No preview text)")

            if len(result.text) > 1000:
                print("\nPreview truncated.")
                
    except (OSError,ValueError,NoExtractableTextError,UnsupportedFileError,) as error:
        print(f"Could not preview this document: {error}")

def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Import, list and inspect local documents.")
    commands = parser.add_subparsers(dest="command", required=True)

    import_parser = commands.add_parser("import", help="Import documents from a folder")
    import_parser.add_argument("folder", help="Folder containing documents")

    commands.add_parser("list", help="List imported documents")

    inspect_parser = commands.add_parser("inspect", help="Inspect one imported document")
    inspect_parser.add_argument("document_id", help="ID shown by the list command")
    return parser


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()

    try:
        if args.command == "import":
            import_folder(args.folder)
        elif args.command == "list":
            show_documents(get_database_records())
        elif args.command == "inspect":
            inspect_document(args.document_id, get_database_records())
    except (FileNotFoundError, NotADirectoryError, ValueError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
