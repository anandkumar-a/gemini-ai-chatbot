
from app.core.conversation import ConversationManager


class MockGeminiClient:

    def __init__(self):
        self.last_usage = {
            "prompt_tokens": 10,
            "response_tokens": 20,
            "total_tokens": 30
        }

    def stream_generate(
        self,
        prompt,
        system_prompt=None,
        history=None
    ):
        yield "This is a partial "

        raise ConnectionError("Simulated connection failure")


def main():

    conversation = ConversationManager()
    client = MockGeminiClient()

    try:
        conversation.send_streaming_message(
            client=client,
            prompt="Explain Python"
        )

    except ConnectionError as error:
        print("\nStreaming failed:", error)

    print("\nConversation messages:", conversation.get_message_count())
    print("Conversation history:", conversation.get_history())

    print(
        "Token usage:",
        conversation.token_tracker.get_summary()
    )


if __name__ == "__main__":
    main()
