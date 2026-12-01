
import os
import math

from dataclasses import dataclass
from functools import lru_cache
from dotenv import load_dotenv


# Load environment variables from .env
load_dotenv()


@dataclass
class Settings:
    """Store application configuration settings."""

    gemini_api_key: str
    gemini_model: str
    temperature: float
    max_output_tokens: int
    request_timeout: int


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """Load, validate and cache application settings."""

    # Read API key
    api_key = os.getenv("GEMINI_API_KEY", "").strip()

    if not api_key or api_key in (
        "your_gemini_api_key_here",
        "paste_your_actual_api_key_here"
    ):
        raise ValueError(
            "GEMINI_API_KEY is missing or invalid. "
            "Please configure your .env file."
        )

    # Read other environment variables
    model = os.getenv(
        "GEMINI_MODEL",
        "gemini-3.5-flash-lite"
    ).strip()

    if not model:
        raise ValueError("GEMINI_MODEL cannot be empty.")

    try:
        temperature = float(
            os.getenv("TEMPERATURE", "0.7")
        )

        max_output_tokens = int(
            os.getenv("MAX_OUTPUT_TOKENS", "1024")
        )

        request_timeout = int(
            os.getenv("REQUEST_TIMEOUT", "30")
        )

    except ValueError:
        raise ValueError(
            "Invalid configuration value. "
            "Check TEMPERATURE, MAX_OUTPUT_TOKENS "
            "and REQUEST_TIMEOUT."
        )

    # Validate temperature
    if not math.isfinite(temperature) or not 0 <= temperature <= 2:
        raise ValueError(
            "TEMPERATURE must be between 0 and 2."
        )

    # Validate maximum output tokens
    if max_output_tokens <= 0:
        raise ValueError(
            "MAX_OUTPUT_TOKENS must be greater than zero."
        )

    # Validate request timeout
    if request_timeout <= 0:
        raise ValueError(
            "REQUEST_TIMEOUT must be greater than zero."
        )

    return Settings(
        gemini_api_key=api_key,
        gemini_model=model,
        temperature=temperature,
        max_output_tokens=max_output_tokens,
        request_timeout=request_timeout
    )
