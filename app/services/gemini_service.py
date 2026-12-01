
import logging

from google import genai
from google.genai import types

from app.config.settings import get_settings
from app.services.llm_client import LLMClient
from app.services.retry_handler import retry_on_failure


logger = logging.getLogger("gemini_chatbot.gemini_service")


class GeminiService(LLMClient):

    def __init__(self):
        self.settings = get_settings()

        self.client = genai.Client(
            api_key=self.settings.gemini_api_key
        )

        # Stores token usage from the latest API request
        self.last_usage = {
            "prompt_tokens": 0,
            "response_tokens": 0,
            "total_tokens": 0
        }

        logger.info("Gemini service initialized successfully.")

    def _build_contents(self, prompt: str, history: list = None):
        """Prepare conversation history and the current user message."""

        if not prompt or not prompt.strip():
            raise ValueError("Prompt cannot be empty.")

        contents = []

        if history:
            for message in history:
                role = message.get("role")
                content = message.get("content")

                if role in ("user", "assistant") and content:
                    contents.append(
                        types.Content(
                            role="user" if role == "user" else "model",
                            parts=[
                                types.Part.from_text(text=content)
                            ]
                        )
                    )

        contents.append(
            types.Content(
                role="user",
                parts=[
                    types.Part.from_text(text=prompt.strip())
                ]
            )
        )

        return contents

    def _extract_usage(self, usage_metadata):
        """Extract token usage from Gemini response metadata."""

        if usage_metadata is None:
            return {
                "prompt_tokens": 0,
                "response_tokens": 0,
                "total_tokens": 0
            }

        return {
            "prompt_tokens": usage_metadata.prompt_token_count or 0,
            "response_tokens": usage_metadata.candidates_token_count or 0,
            "total_tokens": usage_metadata.total_token_count or 0
        }

    @retry_on_failure(
        max_attempts=3,
        initial_delay=1,
        backoff_factor=2
    )
    def generate(
        self,
        prompt: str,
        system_prompt: str = None,
        history: list = None
    ) -> str:
        """Generate a complete response with automatic retries."""

        self.last_usage = self._extract_usage(None)

        logger.info("Gemini response generation started.")

        try:
            contents = self._build_contents(prompt, history)

            response = self.client.models.generate_content(
                model=self.settings.gemini_model,
                contents=contents,
                config=types.GenerateContentConfig(
                    system_instruction=system_prompt,
                    temperature=self.settings.temperature,
                    max_output_tokens=self.settings.max_output_tokens,
                ),
            )

            self.last_usage = self._extract_usage(
                response.usage_metadata
            )

            answer = response.text

            if not answer or not answer.strip():
                raise RuntimeError(
                    "Gemini returned an empty response."
                )

            logger.info(
                "Gemini response generated successfully. "
                "Total tokens: %s",
                self.last_usage["total_tokens"]
            )

            return answer.strip()

        except Exception:
            logger.exception("Gemini response generation failed.")
            raise

    def stream_generate(
        self,
        prompt: str,
        system_prompt: str = None,
        history: list = None
    ):
        """Generate a response as a stream of text chunks."""

        self.last_usage = self._extract_usage(None)

        logger.info("Gemini streaming generation started.")

        try:
            contents = self._build_contents(prompt, history)

            response_stream = self.client.models.generate_content_stream(
                model=self.settings.gemini_model,
                contents=contents,
                config=types.GenerateContentConfig(
                    system_instruction=system_prompt,
                    temperature=self.settings.temperature,
                    max_output_tokens=self.settings.max_output_tokens,
                ),
            )

            received_text = False
            usage_metadata = None

            for chunk in response_stream:

                chunk_usage = getattr(chunk, "usage_metadata", None)

                if chunk_usage is not None:
                    usage_metadata = chunk_usage

                text = chunk.text

                if text:
                    received_text = True
                    yield text

            self.last_usage = self._extract_usage(usage_metadata)

            if not received_text:
                raise RuntimeError(
                    "Gemini returned an empty streaming response."
                )

            logger.info(
                "Gemini streaming completed successfully. "
                "Total tokens: %s",
                self.last_usage["total_tokens"]
            )

        except Exception:
            logger.exception("Gemini streaming generation failed.")
            raise

    def close(self):
        """Close the Gemini client connection."""

        try:
            self.client.close()
            logger.info("Gemini client closed successfully.")

        except Exception:
            logger.exception("Failed to close Gemini client.")
            raise
