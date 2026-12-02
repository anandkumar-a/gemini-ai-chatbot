
from app.database.database import get_connection


class MessageRepository:

    def add_message(self, session_id: str, role: str, content: str):

        if role not in ("user", "assistant"):
            raise ValueError("Invalid message role.")

        if not content or not content.strip():
            raise ValueError("Message content cannot be empty.")

        connection = get_connection()

        try:

            connection.execute(
                """
                INSERT INTO messages (session_id, role, content)
                VALUES (?, ?, ?)
                """,
                (session_id, role, content.strip())
            )

            connection.execute(
                """
                UPDATE sessions
                SET updated_at = CURRENT_TIMESTAMP
                WHERE session_id = ?
                """,
                (session_id,)
            )

            connection.commit()

        finally:
            connection.close()

    def get_messages(self, session_id: str):

        connection = get_connection()

        try:

            messages = connection.execute(
                """
                SELECT role, content, created_at
                FROM messages
                WHERE session_id = ?
                ORDER BY id ASC
                """,
                (session_id,)
            ).fetchall()

            return [dict(message) for message in messages]

        finally:
            connection.close()

    def delete_messages(self, session_id: str):

        connection = get_connection()

        try:

            connection.execute(
                """
                DELETE FROM messages
                WHERE session_id = ?
                """,
                (session_id,)
            )

            connection.commit()

        finally:
            connection.close()
