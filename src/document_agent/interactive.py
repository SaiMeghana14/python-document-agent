"""Interactive menu for the Document Agent."""

from document_agent.catalogue import CATALOGUE_PATH, CatalogueError, load_catalogue
from document_agent.cli import inspect_document, show_documents
from document_agent.importer import import_folder

def main() -> None:
    """Display the Document Agent menu."""
    print("DEBUG: MAIN STARTED")
    while True:
        print("\n" + "=" * 35)
        print(" DOCUMENT AGENT ")
        print("=" * 35)
        print("\n1. Import documents")
        print("2. List documents")
        print("3. Inspect a document")
        print("4. Exit")

        choice = input("\nEnter your choice (1-4): ").strip()
        
        print(f"DEBUG: You entered {choice!r}")

        if choice == "1":
            folder = input("\nEnter the folder path containing documents: ")
            try:
                import_folder(folder)
            except (FileNotFoundError, NotADirectoryError, ValueError) as error:
                print(f"Import error: {error}")

        elif choice == "2":
            try:
                records = load_catalogue(CATALOGUE_PATH)
                show_documents(records)
            except CatalogueError as error:
                print(f"Could not load documents: {error}")

        elif choice == "3":
            document_id = input("\nEnter the document ID: ")
            try:
                records = load_catalogue(CATALOGUE_PATH)
                inspect_document(document_id, records)
            except CatalogueError as error:
                print(f"Could not inspect document: {error}")

        elif choice == "4":
            print("\nExiting Document Agent.")
            break

        else:
            print("\nInvalid choice. Please enter a number between 1 and 4.")

if __name__ == "__main__":
    main()
