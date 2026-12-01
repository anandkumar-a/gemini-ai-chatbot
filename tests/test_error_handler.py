
from google.genai import errors

from app.services.error_handler import get_user_friendly_error


def main():

    test_errors = [
        errors.ClientError(
            code=401,
            response_json={"message": "Invalid API key"}
        ),
        errors.ClientError(
            code=403,
            response_json={"message": "Permission denied"}
        ),
        errors.ClientError(
            code=429,
            response_json={"message": "Rate limit exceeded"}
        ),
        errors.ServerError(
            code=503,
            response_json={"message": "Service unavailable"}
        ),
        TimeoutError("Network timeout"),
        ValueError("Prompt cannot be empty.")
    ]

    for error in test_errors:

        message = get_user_friendly_error(error)

        print("\nTechnical error:", type(error).__name__)
        print("User message:", message)


if __name__ == "__main__":
    main()
