
import logging
import uuid

from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException, Request
from pydantic import BaseModel, Field
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse

from app.config.logging_config import setup_logging
from app.services.gemini_service import GeminiService
from app.services.error_handler import get_user_friendly_error

from app.core.conversation import ConversationManager
from app.core.token_tracker import TokenTracker

from app.prompts.system_prompt import get_system_prompt

from app.database.database import initialize_database
from app.database.session_repository import SessionRepository
from app.database.message_repository import MessageRepository


# ======================================
# LOGGING CONFIGURATION
# ======================================

setup_logging()

logger = logging.getLogger("gemini_chatbot.api")


# ======================================
# APPLICATION LIFESPAN
# ======================================

@asynccontextmanager
async def lifespan(app: FastAPI):

    logger.info("FastAPI application starting.")

    # Initialize SQLite database
    initialize_database()

    # Initialize database repositories
    app.state.session_repository = SessionRepository()
    app.state.message_repository = MessageRepository()

    # Temporary token usage storage
    app.state.usage_trackers = {}

    # Initialize Gemini service
    app.state.gemini = GeminiService()

    logger.info("SQLite database initialized.")
    logger.info("Gemini API service initialized.")

    yield

    # Close Gemini service
    app.state.gemini.close()

    logger.info("FastAPI application stopped.")


# ======================================
# CREATE FASTAPI APPLICATION
# ======================================

app = FastAPI(
    title="Gemini AI Chatbot API",
    description="REST API backend for the Gemini AI Chatbot.",
    version="1.0.0",
    lifespan=lifespan
)


# ======================================
# FRONTEND STATIC FILES
# ======================================

app.mount(
    "/static",
    StaticFiles(directory="app/static"),
    name="static"
)


# ======================================
# REQUEST MODEL
# ======================================

class ChatRequest(BaseModel):

    session_id: str = Field(
        ...,
        min_length=1,
        description="Unique conversation session ID."
    )

    message: str = Field(
        ...,
        min_length=1,
        max_length=10000,
        description="Message sent by the user."
    )


# ======================================
# ROOT ENDPOINT
# ======================================

@app.get("/")
def root():

    return FileResponse("app/static/index.html")


# ======================================
# HEALTH ENDPOINT
# ======================================

@app.get("/health")
def health_check():

    return {
        "status": "healthy",
        "services": {
            "api": "running",
            "logging": "configured",
            "gemini": "not_checked",
            "database": "configured"
        }
    }


# ======================================
# CREATE NEW SESSION
# ======================================

@app.post("/sessions")
def create_session(request: Request):

    session_id = str(uuid.uuid4())

    request.app.state.session_repository.create_session(
        session_id
    )

    logger.info("New conversation session created.")

    return {
        "status": "success",
        "session_id": session_id,
        "message": "Conversation session created successfully."
    }


# ======================================
# CHAT ENDPOINT
# ======================================

@app.post("/chat")
def chat(chat_request: ChatRequest, http_request: Request):

    session_repository = (
        http_request.app.state.session_repository
    )

    session_id = chat_request.session_id

    # Verify session exists
    session = session_repository.get_session(session_id)

    if session is None:

        raise HTTPException(
            status_code=404,
            detail="Conversation session not found."
        )

    if not chat_request.message.strip():

        raise HTTPException(
            status_code=400,
            detail="Message cannot be empty."
        )

    try:

        logger.info("Chat request received.")

        # Restore conversation from SQLite
        conversation = ConversationManager(session_id)

        # Generate Gemini response
        response = conversation.send_message(
            client=http_request.app.state.gemini,
            prompt=chat_request.message,
            system_prompt=get_system_prompt()
        )

        # Update title after the first exchange
        if conversation.get_message_count() == 2:

            session_repository.update_session_title(
                session_id,
                chat_request.message[:25]
            )

        # Store token usage temporarily
        http_request.app.state.usage_trackers[session_id] = (
            conversation.token_tracker
        )

        usage = conversation.token_tracker.get_summary()

        logger.info("Chat request completed successfully.")

        return {
            "status": "success",
            "session_id": session_id,
            "message": response,
            "usage": usage
        }

    except Exception as error:

        logger.exception("Chat API request failed.")

        raise HTTPException(
            status_code=502,
            detail=get_user_friendly_error(error)
        )


# ======================================
# GET CONVERSATION HISTORY
# ======================================

@app.get("/sessions/{session_id}/history")
def get_session_history(session_id: str, request: Request):

    session = request.app.state.session_repository.get_session(
        session_id
    )

    if session is None:

        raise HTTPException(
            status_code=404,
            detail="Conversation session not found."
        )

    history = request.app.state.message_repository.get_messages(
        session_id
    )

    return {
        "status": "success",
        "session_id": session_id,
        "history": [
            {
                "role": message["role"],
                "content": message["content"]
            }
            for message in history
        ]
    }


# ======================================
# GET SESSION TOKEN USAGE
# ======================================

@app.get("/sessions/{session_id}/usage")
def get_session_usage(session_id: str, request: Request):

    session = request.app.state.session_repository.get_session(
        session_id
    )

    if session is None:

        raise HTTPException(
            status_code=404,
            detail="Conversation session not found."
        )

    tracker = request.app.state.usage_trackers.get(
        session_id
    )

    if tracker is None:

        tracker = TokenTracker()

    return {
        "status": "success",
        "session_id": session_id,
        "usage": tracker.get_summary()
    }


# ======================================
# DELETE CONVERSATION SESSION
# ======================================

@app.delete("/sessions/{session_id}")
def delete_session(session_id: str, request: Request):

    deleted = request.app.state.session_repository.delete_session(
        session_id
    )

    if not deleted:

        raise HTTPException(
            status_code=404,
            detail="Conversation session not found."
        )

    # Remove temporary token usage information
    request.app.state.usage_trackers.pop(
        session_id,
        None
    )

    logger.info("Conversation session deleted.")

    return {
        "status": "success",
        "session_id": session_id,
        "message": "Conversation session deleted successfully."
    }
