
from google.genai import errors

from app.services.error_handler import get_user_friendly_error


def main():

    test_errors = [
        errors.ServerError(
            code=502,
            response_json={"message": "Bad gateway"}
        ),
        errors.ServerError(
            code=504,
            response_json={"message": "Gateway timeout"}
        ),
        errors.ClientError(
            code=404,
            response_json={"message": "Model not found"}
        ),
        RuntimeError("Gemini returned an empty response."),
        Exception("Unknown technical error")
    ]

    for error in test_errors:

        print("\nTechnical error:", type(error).__name__)
        print("User message:", get_user_friendly_error(error))


if __name__ == "__main__":
    main()
