
from app.database.database import get_connection, DATABASE_PATH


def check_database():

    print("Database location:", DATABASE_PATH)

    connection = get_connection()

    try:

        # Retrieve all table names
        tables = connection.execute("""
            SELECT name
            FROM sqlite_master
            WHERE type = 'table'
            ORDER BY name
        """).fetchall()

        print("\nDatabase tables:")

        for table in tables:
            print("-", table["name"])

        # Inspect sessions table
        print("\nSessions table columns:")

        session_columns = connection.execute(
            "PRAGMA table_info(sessions)"
        ).fetchall()

        for column in session_columns:
            print("-", column["name"], ":", column["type"])

        # Inspect messages table
        print("\nMessages table columns:")

        message_columns = connection.execute(
            "PRAGMA table_info(messages)"
        ).fetchall()

        for column in message_columns:
            print("-", column["name"], ":", column["type"])

        print("\nDatabase verification successful.")

    finally:
        connection.close()


if __name__ == "__main__":
    check_database()
