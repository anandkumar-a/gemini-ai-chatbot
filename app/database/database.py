
import os
import sqlite3

from pathlib import Path


# Find the main project directory
BASE_DIR = Path(__file__).resolve().parents[2]

# Default local database location
DEFAULT_DATABASE_PATH = BASE_DIR / "data" / "chatbot.db"

# Allow deployment platforms to configure database storage
DATABASE_PATH = Path(
    os.getenv("DATABASE_PATH") or str(DEFAULT_DATABASE_PATH)
)

DATABASE_DIR = DATABASE_PATH.parent


def get_connection():
    """
    Create and return a connection to the SQLite database.
    """

    DATABASE_DIR.mkdir(parents=True, exist_ok=True)

    connection = sqlite3.connect(DATABASE_PATH)

    # Return database rows in dictionary-like format
    connection.row_factory = sqlite3.Row

    # Enable foreign key support
    connection.execute("PRAGMA foreign_keys = ON")

    return connection


def initialize_database():
    """
    Create database tables and apply safe schema updates.
    """

    connection = get_connection()

    try:

        # Create sessions table if it does not exist.
        connection.execute("""
            CREATE TABLE IF NOT EXISTS sessions (
                session_id TEXT PRIMARY KEY,
                title TEXT NOT NULL DEFAULT 'New Conversation',
                created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                updated_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # Create messages table if it does not exist.
        connection.execute("""
            CREATE TABLE IF NOT EXISTS messages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                session_id TEXT NOT NULL,
                role TEXT NOT NULL CHECK (
                    role IN ('user', 'assistant')
                ),
                content TEXT NOT NULL,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP,

                FOREIGN KEY (session_id)
                REFERENCES sessions(session_id)
                ON DELETE CASCADE
            )
        """)

        # Check which columns already exist.
        columns = connection.execute(
            "PRAGMA table_info(sessions)"
        ).fetchall()

        column_names = [
            column["name"] for column in columns
        ]

        # Add pinned column to existing databases if needed.
        if "pinned" not in column_names:

            connection.execute("""
                ALTER TABLE sessions
                ADD COLUMN pinned INTEGER NOT NULL DEFAULT 0
            """)

            print("Pinned conversations feature added.")

        # Add archived column to existing databases if needed.
        if "archived" not in column_names:

            connection.execute("""
                ALTER TABLE sessions
                ADD COLUMN archived INTEGER NOT NULL DEFAULT 0
            """)

            print("Archived conversations feature added.")

        connection.commit()

        print("SQLite database initialized successfully.")

    except sqlite3.Error:

        connection.rollback()
        raise

    finally:

        connection.close()
