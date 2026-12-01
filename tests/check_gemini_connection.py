
from app.services.gemini_service import GeminiService


def main():

    service = None

    try:
        print("Connecting to Gemini...")

        service = GeminiService()

        question = "Explain Artificial Intelligence in 3 simple sentences."

        print("\nYou:", question)

        answer = service.generate(question)

        print("\nGemini:", answer)

        print("\nGemini API connection successful!")

    except Exception as error:
        print("\nConnection failed!")
        print("Error type:", type(error).__name__)
        print("Error details:", error)

    finally:
        if service is not None:
            service.close()


if __name__ == "__main__":
    main()
