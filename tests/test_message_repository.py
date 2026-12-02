
import uuid

from app.database.database import initialize_database
from app.database.session_repository import SessionRepository
from app.database.message_repository import MessageRepository


def test_message_repository():

    initialize_database()

    session_repository = SessionRepository()
    message_repository = MessageRepository()

    session_id = str(uuid.uuid4())

    # Create a test session
    session_repository.create_session(session_id)

    # Save user and assistant messages
    message_repository.add_message(
        session_id,
        "user",
        "Hello Gemini"
    )

    message_repository.add_message(
        session_id,
        "assistant",
        "Hello! How can I help you?"
    )

    # Retrieve conversation messages
    messages = message_repository.get_messages(session_id)

    assert len(messages) == 2

    assert messages[0]["role"] == "user"
    assert messages[0]["content"] == "Hello Gemini"

    assert messages[1]["role"] == "assistant"
    assert messages[1]["content"] == "Hello! How can I help you?"

    # Test invalid role
    try:
        message_repository.add_message(
            session_id,
            "admin",
            "Invalid message"
        )
        assert False, "Invalid role should raise ValueError."

    except ValueError:
        pass

    # Test empty message
    try:
        message_repository.add_message(
            session_id,
            "user",
            " "
        )
        assert False, "Empty message should raise ValueError."

    except ValueError:
        pass

    # Test deleting messages
    message_repository.delete_messages(session_id)

    messages = message_repository.get_messages(session_id)

    assert len(messages) == 0

    # Delete test session
    deleted = session_repository.delete_session(session_id)

    assert deleted is True

    print("All message repository tests passed.")


if __name__ == "__main__":
    test_message_repository()
