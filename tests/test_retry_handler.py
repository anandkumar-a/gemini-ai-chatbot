
from google.genai import errors

from app.services.retry_handler import is_retryable_error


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
        ValueError("Invalid input")
    ]

    for error in test_errors:

        result = is_retryable_error(error)

        print(
            type(error).__name__,
            "| Status:",
            getattr(error, "code", "N/A"),
            "| Retry:",
            result
        )


if __name__ == "__main__":
    main()
