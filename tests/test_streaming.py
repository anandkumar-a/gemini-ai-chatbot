
from app.services.gemini_service import GeminiService
from app.prompts.system_prompt import get_system_prompt
from app.core.conversation import ConversationManager


def main():

    service = None

    try:
        service = GeminiService()
        conversation = ConversationManager()

        system_prompt = get_system_prompt()

        print("=" * 50)
        print("GEMINI AI CHATBOT - STREAMING TEST")
        print("=" * 50)

        question = "Explain Artificial Intelligence with examples."

        print("\nYou:", question)
        print("\nGemini: ", end="", flush=True)

        # Stream response
        answer = conversation.send_streaming_message(
            client=service,
            prompt=question,
            system_prompt=system_prompt
        )

        print("\n\nStreaming completed!")

        # Verify conversation history
        print("\nConversation statistics:")
        print(
            "Total messages:",
            conversation.get_message_count()
        )

        print(
            "Stored assistant response:",
            len(answer),
            "characters"
        )

    except Exception as error:
        print("\n\nStreaming failed!")
        print("Error type:", type(error).__name__)
        print("Error details:", error)

    finally:
        if service:
            service.close()


if __name__ == "__main__":
    main()

