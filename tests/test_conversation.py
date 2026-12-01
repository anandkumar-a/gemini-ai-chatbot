
from app.services.gemini_service import GeminiService
from app.prompts.system_prompt import get_system_prompt
from app.core.conversation import ConversationManager


def main():

    service = None

    try:
        # Initialize services
        service = GeminiService()
        conversation = ConversationManager()

        system_prompt = get_system_prompt()

        print("=" * 50)
        print("GEMINI AI CHATBOT - CONVERSATION TEST")
        print("=" * 50)

        # First message
        question1 = "What is Python?"

        print("\nYou:", question1)

        answer1 = conversation.send_message(
            client=service,
            prompt=question1,
            system_prompt=system_prompt
        )

        print("\nGemini:", answer1)

        # Second message
        question2 = "What are its advantages?"

        print("\nYou:", question2)

        answer2 = conversation.send_message(
            client=service,
            prompt=question2,
            system_prompt=system_prompt
        )

        print("\nGemini:", answer2)

        # Third message
        question3 = "Give me three real-world applications."

        print("\nYou:", question3)

        answer3 = conversation.send_message(
            client=service,
            prompt=question3,
            system_prompt=system_prompt
        )

        print("\nGemini:", answer3)

        # Display conversation statistics
        print("\n" + "=" * 50)
        print("CONVERSATION STATISTICS")
        print("=" * 50)

        print(
            "Total messages:",
            conversation.get_message_count()
        )

        print(
            "Conversation turns:",
            conversation.get_message_count() // 2
        )

    except Exception as error:
        print("\nError:", type(error).__name__, error)

    finally:
        if service:
            service.close()


if __name__ == "__main__":
    main()
