
from app.services.gemini_service import GeminiService


def main():

    service = None

    try:
        service = GeminiService()

        question = "Explain Python in three simple sentences."

        print("\nYou:", question)

        answer = service.generate(
            prompt=question,
            system_prompt="Answer clearly and concisely."
        )

        print("\nGemini:", answer)

        print("\nLatest request usage:")
        print(service.last_usage)

        print("\nRetry integration test successful!")

    except Exception as error:
        print("\nRequest failed!")
        print("Error:", type(error).__name__, error)

    finally:
        if service:
            service.close()


if __name__ == "__main__":
    main()
