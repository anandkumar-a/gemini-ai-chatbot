
import uuid

from app.database.database import initialize_database
from app.database.session_repository import SessionRepository
from app.core.conversation import ConversationManager


def test_conversation_persistence():

    initialize_database()

    session_repository = SessionRepository()

    session_id = str(uuid.uuid4())

    session_repository.create_session(session_id)

    # Create a conversation linked to SQLite
    conversation = ConversationManager(session_id)

    conversation.add_message("user", "Hello Gemini")
    conversation.add_message("assistant", "Hello! How can I help?")

    assert conversation.get_message_count() == 2

    # Create a new manager for the same session
    restored_conversation = ConversationManager(session_id)

    history = restored_conversation.get_history()

    assert len(history) == 2
    assert history[0]["role"] == "user"
    assert history[0]["content"] == "Hello Gemini"

    assert history[1]["role"] == "assistant"
    assert history[1]["content"] == "Hello! How can I help?"

    # Clean up test data
    session_repository.delete_session(session_id)

    print("Conversation persistence test passed.")


if __name__ == "__main__":
    test_conversation_persistence()
