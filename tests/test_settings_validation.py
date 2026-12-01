
import os

from app.config.settings import get_settings


def run_test(test_name, updates):

    original_values = {
        key: os.environ.get(key)
        for key in updates
    }

    try:
        for key, value in updates.items():
            if value is None:
                os.environ.pop(key, None)
            else:
                os.environ[key] = value

        get_settings.cache_clear()

        try:
            get_settings()
            print(f"FAILED: {test_name} was accepted.")

        except ValueError as error:
            print(f"PASSED: {test_name}")
            print("Reason:", error)

    finally:
        for key, value in original_values.items():
            if value is None:
                os.environ.pop(key, None)
            else:
                os.environ[key] = value

        get_settings.cache_clear()


def main():

    print("\nCONFIGURATION VALIDATION TESTS")
    print("=" * 45)

    run_test(
        "Missing API key",
        {"GEMINI_API_KEY": None}
    )

    run_test(
        "Invalid temperature",
        {"TEMPERATURE": "3.5"}
    )

    run_test(
        "Invalid maximum output tokens",
        {"MAX_OUTPUT_TOKENS": "-100"}
    )

    run_test(
        "Invalid request timeout",
        {"REQUEST_TIMEOUT": "0"}
    )

    run_test(
        "Empty model name",
        {"GEMINI_MODEL": ""}
    )

    print("=" * 45)


if __name__ == "__main__":
    main()
