
import httpx
from google.genai import errors as genai_errors


def get_user_friendly_error(error):
    """Convert technical errors into understandable messages."""

    # Google Gemini API errors
    if isinstance(error, genai_errors.APIError):

        status_code = error.code

        if status_code == 400:
            return "Invalid request. Please check your message and try again."

        elif status_code == 401:
            return "Authentication failed. Please check your Gemini API key."

        elif status_code == 403:
            return (
                "Access denied. Your API key may not have "
                "permission to use this model."
            )

        elif status_code == 404:
            return "The requested Gemini model or resource was not found."

        elif status_code == 429:
            return "Gemini rate limit reached. Please wait and try again."

        elif status_code in (502, 503, 504):
            return (
                "Gemini service is temporarily unavailable. "
                "Please try again later."
            )

        elif isinstance(status_code, int) and status_code >= 500:
            return "Gemini server error. Please try again later."

        return "A Gemini API error occurred. Please try again."

    # Timeout errors
    if isinstance(error, (TimeoutError, httpx.TimeoutException)):
        return (
            "The request timed out. "
            "Please check your connection and try again."
        )

    # Network connection errors
    if isinstance(error, (ConnectionError, httpx.TransportError)):
        return (
            "Unable to connect to Gemini. "
            "Please check your internet connection."
        )

    # Input validation errors
    if isinstance(error, ValueError):
        return str(error)

    # Application runtime errors
    if isinstance(error, RuntimeError):
        return str(error)

    # Unexpected errors
    return "An unexpected error occurred. Please try again."
