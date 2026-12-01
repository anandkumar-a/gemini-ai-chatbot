
import os
from dataclasses import dataclass

from dotenv import load_dotenv


# Load environment variables from .env
load_dotenv()


@dataclass
class Settings:
    gemini_api_key: str
    gemini_model: str
    temperature: float
    max_output_tokens: int
    request_timeout: int


def get_settings() -> Settings:
    """Load and validate application settings."""

    api_key = os.getenv("GEMINI_API_KEY")

    if not api_key or api_key == "paste_your_actual_api_key_here":
        raise ValueError(
            "GEMINI_API_KEY is missing. "
            "Please configure your .env file."
        )

    return Settings(
        gemini_api_key=api_key,
        gemini_model=os.getenv(
            "GEMINI_MODEL", "gemini-3.5-flash-lite"
        ),
        temperature=float(os.getenv("TEMPERATURE", "0.7")),
        max_output_tokens=int(
            os.getenv("MAX_OUTPUT_TOKENS", "1024")
        ),
        request_timeout=int(
            os.getenv("REQUEST_TIMEOUT", "30")
        ),
    )
