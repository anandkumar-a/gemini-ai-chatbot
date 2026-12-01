
from app.services.gemini_service import GeminiService
from app.core.conversation import ConversationManager
from app.prompts.system_prompt import get_system_prompt


def main():

    service = None

    try:
        service = GeminiService()

        conversation = ConversationManager()
        system_prompt = get_system_prompt()

        question = "Explain Machine Learning with examples."

        print("\nYou:", question)
        print("\nGemini: ", end="", flush=True)

        conversation.send_streaming_message(
            client=service,
            prompt=question,
            system_prompt=system_prompt
        )

        print("\n\nLatest request usage:")
        print(service.last_usage)

        conversation.token_tracker.display_summary()

    except Exception as error:
        print("\nError:", type(error).__name__, error)

    finally:
        if service:
            service.close()


if __name__ == "__main__":
    main()
