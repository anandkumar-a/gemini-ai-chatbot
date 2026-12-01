
import logging

from app.services.gemini_service import GeminiService
from app.services.error_handler import get_user_friendly_error
from app.core.conversation import ConversationManager
from app.prompts.system_prompt import get_system_prompt


logging.basicConfig(
    level=logging.WARNING,
    format="%(levelname)s: %(message)s"
)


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
    gemini = None
    conversation = ConversationManager()
    system_prompt = get_system_prompt()

    # Streaming is enabled by default.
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
                break

            elif command == "/help":
                display_help()
                continue

            elif command == "/clear":
                conversation.clear_history()
                print("\nConversation history cleared.\n")
                continue

            elif command == "/usage":
                conversation.token_tracker.display_summary()
                print()
                continue

            elif command == "/stream":
                streaming_enabled = not streaming_enabled

                status = "enabled" if streaming_enabled else "disabled"

                print(f"\nStreaming responses {status}.\n")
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
                print("\n\nError:", get_user_friendly_error(error))
                print()

    except KeyboardInterrupt:
        print("\n\nChatbot interrupted by user.")

    except Exception as error:
        print("\nUnable to start chatbot:")
        print(get_user_friendly_error(error))

    finally:
        if gemini is not None:
            gemini.close()

        print("\nChatbot closed.")


if __name__ == "__main__":
    main()
