
import sqlite3

from pathlib import Path


# Find the main project directory
BASE_DIR = Path(__file__).resolve().parents[2]

# Database file location
DATABASE_DIR = BASE_DIR / "data"
DATABASE_PATH = DATABASE_DIR / "chatbot.db"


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
    Create the database tables if they do not already exist.
    """

    connection = get_connection()

    try:

        connection.execute("""
            CREATE TABLE IF NOT EXISTS sessions (
                session_id TEXT PRIMARY KEY,
                title TEXT NOT NULL DEFAULT 'New Conversation',
                created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                updated_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        """)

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

        connection.commit()

        print("SQLite database initialized successfully.")

    except sqlite3.Error:

        connection.rollback()
        raise

    finally:

        connection.close()
