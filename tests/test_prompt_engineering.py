
from app.services.gemini_service import GeminiService
from app.prompts.system_prompt import get_system_prompt


def main():

    service = None

    try:
        service = GeminiService()

        # Load chatbot instructions
        system_prompt = get_system_prompt()

        # User question
        question = "What is a Python function?"

        print("System Prompt Loaded!")
        print("\nUser:", question)

        # Generate response
        answer = service.generate(
            prompt=question,
            system_prompt=system_prompt
        )

        print("\nChatbot:", answer)

    except Exception as error:
        print("\nError:", type(error).__name__, error)

    finally:
        if service:
            service.close()


if __name__ == "__main__":
    main()
