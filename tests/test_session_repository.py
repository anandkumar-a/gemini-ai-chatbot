
import uuid

from app.database.database import initialize_database, get_connection
from app.database.session_repository import SessionRepository


def test_session_repository():

    initialize_database()

    repository = SessionRepository()

    session_id = str(uuid.uuid4())

    # Test session creation
    repository.create_session(session_id)

    session = repository.get_session(session_id)

    assert session is not None
    assert session["session_id"] == session_id
    assert session["title"] == "New Conversation"

    # Test title update
    repository.update_session_title(
        session_id,
        "Python Learning"
    )

    session = repository.get_session(session_id)

    assert session["title"] == "Python Learning"

    # Test retrieving all sessions
    sessions = repository.get_all_sessions()

    assert any(
        item["session_id"] == session_id
        for item in sessions
    )

    # Test session deletion
    deleted = repository.delete_session(session_id)

    assert deleted is True
    assert repository.get_session(session_id) is None

    print("All session repository tests passed.")


if __name__ == "__main__":
    test_session_repository()
