import getpass
import psycopg

password = getpass.getpass("Enter PostgreSQL password: ")
try:
    with psycopg.connect(
        host="localhost",
        dbname="document_agent_db",
        user="postgres",
        password=password,
        port=5432,
    ) as connection:

        with connection.cursor() as cursor:
            cursor.execute(
                """
                UPDATE documents
                SET status = %s
                WHERE filename = %s
                """,
                ("rollback_test", "company_policy.txt"),
            )

            print("Update executed!")

            # Deliberately invalid SQL
            cursor.execute("SELECT * FROM invalid_table")

    print("Transaction committed!")

except psycopg.OperationalError as error:
    print("Database connection failed:", error)
