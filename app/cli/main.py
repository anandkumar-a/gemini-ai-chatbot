
import logging

from app.config.logging_config import setup_logging
from app.services.gemini_service import GeminiService
from app.services.error_handler import get_user_friendly_error
from app.core.conversation import ConversationManager
from app.prompts.system_prompt import get_system_prompt


logger = logging.getLogger("gemini_chatbot.cli")


def display_welcome():
    print("\n" + "=" * 55)
    print("          GEMINI AI CHATBOT")
    print("=" * 55)
    print("Welcome! I am your AI assistant.")
    print("\nAvailable commands:")
    print("  /help     - Show available commands")
    print("  /clear    - Clear conversation history")
    print("  /usage    - Display token usage")
    print("  /stream   - Toggle streaming responses")
    print("  /exit     - Exit the chatbot")
    print("=" * 55)


def display_help():
    print("\nAVAILABLE COMMANDS")
    print("-" * 35)
    print("/help     - Show available commands")
    print("/clear    - Clear conversation history")
    print("/usage    - Display token usage")
    print("/stream   - Toggle streaming responses")
    print("/exit     - Exit the chatbot")
    print("-" * 35)


def main():

    # Initialize centralized logging
    setup_logging()

    logger.info("Chatbot application started.")

    gemini = None
    conversation = ConversationManager()
    system_prompt = get_system_prompt()

    streaming_enabled = True

    display_welcome()

    try:
        gemini = GeminiService()

        print("\nGemini is ready! Start chatting.\n")

        while True:

            user_input = input("You: ").strip()

            if not user_input:
                print("Please enter a message.\n")
                continue

            command = user_input.lower()

            if command == "/exit":
                print("\nThank you for using Gemini AI Chatbot!")
                logger.info("User requested chatbot exit.")
                break

            elif command == "/help":
                display_help()
                continue

            elif command == "/clear":
                conversation.clear_history()
                print("\nConversation history cleared.\n")
                logger.info("Conversation history cleared.")
                continue

            elif command == "/usage":
                conversation.token_tracker.display_summary()
                print()
                logger.info("Token usage summary displayed.")
                continue

            elif command == "/stream":
                streaming_enabled = not streaming_enabled

                status = "enabled" if streaming_enabled else "disabled"

                print(f"\nStreaming responses {status}.\n")

                logger.info(
                    "Streaming mode changed: %s",
                    status
                )
                continue

            try:
                print("\nGemini: ", end="", flush=True)

                if streaming_enabled:
                    conversation.send_streaming_message(
                        client=gemini,
                        prompt=user_input,
                        system_prompt=system_prompt
                    )
                    print("\n")

                else:
                    response = conversation.send_message(
                        client=gemini,
                        prompt=user_input,
                        system_prompt=system_prompt
                    )
                    print(response)
                    print()

            except Exception as error:
                logger.exception("Chatbot request failed.")

                print(
                    "\n\nError:",
                    get_user_friendly_error(error)
                )
                print()

    except KeyboardInterrupt:
        print("\n\nChatbot interrupted by user.")
        logger.warning("Chatbot interrupted by user.")

    except Exception as error:
        logger.exception("Unable to start chatbot.")

        print("\nUnable to start chatbot:")
        print(get_user_friendly_error(error))

    finally:

        if gemini is not None:
            gemini.close()

        logger.info("Chatbot application stopped.")

        print("\nChatbot closed.")


if __name__ == "__main__":
    main()
