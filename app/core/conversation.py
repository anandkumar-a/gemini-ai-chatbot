
from app.core.token_tracker import TokenTracker
from app.database.message_repository import MessageRepository


class ConversationManager:

    def __init__(self, session_id=None):

        self.session_id = session_id
        self.history = []
        self.token_tracker = TokenTracker()

        self.message_repository = MessageRepository()

        # Restore messages from SQLite when a session ID is provided
        if self.session_id:
            self.history = self.message_repository.get_messages(
                self.session_id
            )

            # Keep only the fields used by the existing conversation logic
            self.history = [
                {
                    "role": message["role"],
                    "content": message["content"]
                }
                for message in self.history
            ]

    def add_message(self, role: str, content: str):

        if role not in ("user", "assistant"):
            raise ValueError("Invalid message role.")

        if not content or not content.strip():
            raise ValueError("Message content cannot be empty.")

        clean_content = content.strip()

        self.history.append({
            "role": role,
            "content": clean_content
        })

        # Save the message to SQLite
        if self.session_id:
            self.message_repository.add_message(
                self.session_id,
                role,
                clean_content
            )

    def get_history(self):
        return self.history.copy()

    def clear_history(self):

        self.history.clear()

        if self.session_id:
            self.message_repository.delete_messages(
                self.session_id
            )

    def get_message_count(self):
        return len(self.history)

    def send_message(
        self,
        client,
        prompt: str,
        system_prompt: str = None
    ) -> str:

        if not prompt or not prompt.strip():
            raise ValueError("Message cannot be empty.")

        response = client.generate(
            prompt=prompt,
            system_prompt=system_prompt,
            history=self.get_history()
        )

        self._record_usage(client)

        self.add_message("user", prompt)
        self.add_message("assistant", response)

        return response

    def send_streaming_message(
        self,
        client,
        prompt: str,
        system_prompt: str = None
    ):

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

        self._record_usage(client)

        self.add_message("user", prompt)
        self.add_message("assistant", response)

        return response

    def _record_usage(self, client):

        usage = getattr(client, "last_usage", None)

        if not usage:
            return

        self.token_tracker.add_usage(
            prompt_tokens=usage.get("prompt_tokens", 0),
            response_tokens=usage.get("response_tokens", 0),
            total_tokens=usage.get("total_tokens", 0)
        )
