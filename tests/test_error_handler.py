
import pytest
import httpx

from google.genai import errors as genai_errors

from app.services.error_handler import get_user_friendly_error


# Test Gemini client errors
@pytest.mark.parametrize(
    "status_code, expected_message",
    [
        (400, "Invalid request. Please check your message and try again."),
        (401, "Authentication failed. Please check your Gemini API key."),
        (
            403,
            "Access denied. Your API key may not have permission to use this model."
        ),
        (404, "The requested Gemini model or resource was not found."),
        (429, "Gemini rate limit reached. Please wait and try again."),
    ]
)
def test_gemini_client_errors(status_code, expected_message):

    error = genai_errors.ClientError(
        code=status_code,
        response_json={"message": "Test error"}
    )

    result = get_user_friendly_error(error)

    assert result == expected_message


# Test Gemini server errors
@pytest.mark.parametrize(
    "status_code, expected_message",
    [
        (
            502,
            "Gemini service is temporarily unavailable. Please try again later."
        ),
        (
            503,
            "Gemini service is temporarily unavailable. Please try again later."
        ),
        (
            504,
            "Gemini service is temporarily unavailable. Please try again later."
        ),
        (501, "Gemini server error. Please try again later."),
    ]
)
def test_gemini_server_errors(status_code, expected_message):

    error = genai_errors.ServerError(
        code=status_code,
        response_json={"message": "Server error"}
    )

    result = get_user_friendly_error(error)

    assert result == expected_message


# Test unrecognized Gemini API error
def test_unknown_gemini_api_error():

    error = genai_errors.ClientError(
        code=418,
        response_json={"message": "Unknown error"}
    )

    result = get_user_friendly_error(error)

    assert result == "A Gemini API error occurred. Please try again."


# Test timeout errors
@pytest.mark.parametrize(
    "error",
    [
        TimeoutError("Request timed out"),
        httpx.ReadTimeout("Request timed out"),
    ]
)
def test_timeout_errors(error):

    result = get_user_friendly_error(error)

    assert result == (
        "The request timed out. "
        "Please check your connection and try again."
    )


# Test network connection errors
@pytest.mark.parametrize(
    "error",
    [
        ConnectionError("Connection failed"),
        httpx.ConnectError("Connection failed"),
    ]
)
def test_network_connection_errors(error):

    result = get_user_friendly_error(error)

    assert result == (
        "Unable to connect to Gemini. "
        "Please check your internet connection."
    )


# Test input validation errors
def test_value_error():

    error = ValueError("Prompt cannot be empty.")

    result = get_user_friendly_error(error)

    assert result == "Prompt cannot be empty."


# Test application runtime errors
def test_runtime_error():

    error = RuntimeError("Gemini returned an empty response.")

    result = get_user_friendly_error(error)

    assert result == "Gemini returned an empty response."


# Test unexpected errors
def test_unexpected_error():

    error = Exception("Unexpected technical error")

    result = get_user_friendly_error(error)

    assert result == (
        "An unexpected error occurred. Please try again."
    )
