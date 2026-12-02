
import logging
import uuid

from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException, Request
from pydantic import BaseModel, Field

from app.config.logging_config import setup_logging
from app.services.gemini_service import GeminiService
from app.services.error_handler import get_user_friendly_error
from app.core.conversation import ConversationManager
from app.prompts.system_prompt import get_system_prompt

from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse

# Initialize logging
setup_logging()

logger = logging.getLogger("gemini_chatbot.api")


# Initialize application services
@asynccontextmanager
async def lifespan(app: FastAPI):

    logger.info("FastAPI application starting.")

    app.state.gemini = GeminiService()

    # Store independent conversation sessions
    app.state.sessions = {}

    logger.info("Gemini API service initialized.")

    yield

    app.state.sessions.clear()
    app.state.gemini.close()

    logger.info("FastAPI application stopped.")


# Create FastAPI application
app = FastAPI(
    title="Gemini AI Chatbot API",
    description="REST API backend for the Gemini AI Chatbot.",
    version="1.0.0",
    lifespan=lifespan
)

# Serve frontend CSS and JavaScript files
app.mount(
    "/static",
    StaticFiles(directory="app/static"),
    name="static"
)

# Request model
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


# Root endpoint
@app.get("/")
def root():

    return FileResponse("app/static/index.html")


# Health endpoint
@app.get("/health")
def health_check():

    return {
        "status": "healthy",
        "services": {
            "api": "running",
            "logging": "configured",
            "gemini": "not_checked"
        }
    }


# Create a new conversation session
@app.post("/sessions")
def create_session(request: Request):

    session_id = str(uuid.uuid4())

    request.app.state.sessions[session_id] = ConversationManager()

    logger.info("New conversation session created.")

    return {
        "status": "success",
        "session_id": session_id,
        "message": "Conversation session created successfully."
    }


# Chat endpoint
@app.post("/chat")
def chat(chat_request: ChatRequest, http_request: Request):

    sessions = http_request.app.state.sessions

    session_id = chat_request.session_id

    # Validate session
    if session_id not in sessions:
        raise HTTPException(
            status_code=404,
            detail="Conversation session not found."
        )

    # Validate message
    if not chat_request.message.strip():
        raise HTTPException(
            status_code=400,
            detail="Message cannot be empty."
        )

    gemini = http_request.app.state.gemini
    conversation = sessions[session_id]

    try:

        logger.info("Chat request received.")

        response = conversation.send_message(
            client=gemini,
            prompt=chat_request.message,
            system_prompt=get_system_prompt()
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


# Get conversation history
@app.get("/sessions/{session_id}/history")
def get_session_history(session_id: str, request: Request):

    sessions = request.app.state.sessions

    if session_id not in sessions:
        raise HTTPException(
            status_code=404,
            detail="Conversation session not found."
        )

    conversation = sessions[session_id]

    return {
        "status": "success",
        "session_id": session_id,
        "history": conversation.get_history()
    }


# Get session token usage
@app.get("/sessions/{session_id}/usage")
def get_session_usage(session_id: str, request: Request):

    sessions = request.app.state.sessions

    if session_id not in sessions:
        raise HTTPException(
            status_code=404,
            detail="Conversation session not found."
        )

    conversation = sessions[session_id]

    return {
        "status": "success",
        "session_id": session_id,
        "usage": conversation.token_tracker.get_summary()
    }


# Delete a conversation session
@app.delete("/sessions/{session_id}")
def delete_session(session_id: str, request: Request):

    sessions = request.app.state.sessions

    if session_id not in sessions:
        raise HTTPException(
            status_code=404,
            detail="Conversation session not found."
        )

    del sessions[session_id]

    logger.info("Conversation session deleted.")

    return {
        "status": "success",
        "session_id": session_id,
        "message": "Conversation session deleted successfully."
    }
