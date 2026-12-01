
from app.config.settings import get_settings


def main():

    try:
        settings = get_settings()

        print("\nCONFIGURATION LOADED SUCCESSFULLY")
        print("-" * 40)

        print("Gemini API Key: Configured")
        print("Gemini Model:", settings.gemini_model)
        print("Temperature:", settings.temperature)
        print("Maximum Output Tokens:", settings.max_output_tokens)
        print("Request Timeout:", settings.request_timeout)

        print("-" * 40)

    except ValueError as error:
        print("\nConfiguration Error:", error)


if __name__ == "__main__":
    main()
