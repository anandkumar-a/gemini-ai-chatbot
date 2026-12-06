
from app.database.database import get_connection


class SessionRepository:

    def create_session(
        self,
        session_id: str,
        title: str = "New Conversation"
    ):

        connection = get_connection()

        try:

            connection.execute(
                """
                INSERT INTO sessions (session_id, title)
                VALUES (?, ?)
                """,
                (session_id, title)
            )

            connection.commit()

        finally:

            connection.close()

    def get_session(self, session_id: str):

        connection = get_connection()

        try:

            session = connection.execute(
                """
                SELECT *
                FROM sessions
                WHERE session_id = ?
                """,
                (session_id,)
            ).fetchone()

            return dict(session) if session else None

        finally:

            connection.close()

    def get_all_sessions(self):

        """
        Retrieve all active conversations.
        Pinned conversations appear first.
        """

        connection = get_connection()

        try:

            sessions = connection.execute(
                """
                SELECT *
                FROM sessions
                WHERE archived = 0
                ORDER BY pinned DESC, updated_at DESC
                """
            ).fetchall()

            return [
                dict(session)
                for session in sessions
            ]

        finally:

            connection.close()

    def get_archived_sessions(self):

        """
        Retrieve all archived conversations.
        """

        connection = get_connection()

        try:

            sessions = connection.execute(
                """
                SELECT *
                FROM sessions
                WHERE archived = 1
                ORDER BY updated_at DESC
                """
            ).fetchall()

            return [
                dict(session)
                for session in sessions
            ]

        finally:

            connection.close()

    def set_session_archived(
        self,
        session_id: str,
        archived: bool
    ):

        """
        Archive or restore a conversation.
        """

        connection = get_connection()

        try:

            cursor = connection.execute(
                """
                UPDATE sessions
                SET archived = ?
                WHERE session_id = ?
                """,
                (1 if archived else 0, session_id)
            )

            connection.commit()

            return cursor.rowcount > 0

        finally:

            connection.close()

    def update_session_title(
        self,
        session_id: str,
        title: str
    ):

        connection = get_connection()

        try:

            cursor = connection.execute(
                """
                UPDATE sessions
                SET title = ?, updated_at = CURRENT_TIMESTAMP
                WHERE session_id = ?
                """,
                (title, session_id)
            )

            connection.commit()

            return cursor.rowcount > 0

        finally:

            connection.close()

    def update_session_activity(self, session_id: str):

        """
        Update the last-activity timestamp for a conversation.
        """

        connection = get_connection()

        try:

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

    def set_session_pinned(
        self,
        session_id: str,
        pinned: bool
    ):

        """
        Pin or unpin a conversation.
        """

        connection = get_connection()

        try:

            cursor = connection.execute(
                """
                UPDATE sessions
                SET pinned = ?
                WHERE session_id = ?
                """,
                (1 if pinned else 0, session_id)
            )

            connection.commit()

            return cursor.rowcount > 0

        finally:

            connection.close()

    def delete_session(self, session_id: str):

        connection = get_connection()

        try:

            cursor = connection.execute(
                """
                DELETE FROM sessions
                WHERE session_id = ?
                """,
                (session_id,)
            )

            connection.commit()

            return cursor.rowcount > 0

        finally:

            connection.close()
