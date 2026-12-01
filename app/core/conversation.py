
from app.core.token_tracker import TokenTracker


class ConversationManager:
    """
    Manage multi-turn conversation history and token usage.
    """

    def __init__(self):
        self.history = []
        self.token_tracker = TokenTracker()

    def add_message(self, role: str, content: str):
        """Add a message to conversation history."""

        if role not in ("user", "assistant"):
            raise ValueError("Invalid message role.")

        if not content or not content.strip():
            raise ValueError("Message content cannot be empty.")

        self.history.append({
            "role": role,
            "content": content.strip()
        })

    def get_history(self):
        """Return a copy of conversation history."""

        return self.history.copy()

    def clear_history(self):
        """Clear conversation history."""

        self.history.clear()

    def get_message_count(self):
        """Return the number of stored messages."""

        return len(self.history)

    def send_message(
        self,
        client,
        prompt: str,
        system_prompt: str = None
    ) -> str:
        """Generate a response and maintain conversation history."""

        if not prompt or not prompt.strip():
            raise ValueError("Message cannot be empty.")

        response = client.generate(
            prompt=prompt,
            system_prompt=system_prompt,
            history=self.get_history()
        )

        # Record token usage once.
        self._record_usage(client)

        # Save messages after successful generation.
        self.add_message("user", prompt)
        self.add_message("assistant", response)

        return response

    def send_streaming_message(
        self,
        client,
        prompt: str,
        system_prompt: str = None
    ):
        """Generate a streaming response and maintain history."""

        if not prompt or not prompt.strip():
            raise ValueError("Message cannot be empty.")

        response_parts = []

        for chunk in client.stream_generate(
            prompt=prompt,
            system_prompt=system_prompt,
            history=self.get_history()
        ):
            response_parts.append(chunk)
            print(chunk, end="", flush=True)

        response = "".join(response_parts)

        if not response.strip():
            raise RuntimeError("Empty streaming response.")

        # Record token usage once.
        self._record_usage(client)

        # Save messages after successful streaming.
        self.add_message("user", prompt)
        self.add_message("assistant", response)

        return response

    def _record_usage(self, client):
        """Record token usage reported by the LLM client."""

        usage = getattr(client, "last_usage", None)

        if not usage:
            return

        self.token_tracker.add_usage(
            prompt_tokens=usage.get("prompt_tokens", 0),
            response_tokens=usage.get("response_tokens", 0),
            total_tokens=usage.get("total_tokens", 0)
        )
