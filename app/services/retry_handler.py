
import time
import logging
from functools import wraps

import httpx
from google.genai import errors as genai_errors


logger = logging.getLogger(__name__)


RETRYABLE_STATUS_CODES = {
    429,  # Rate limit
    500,  # Internal server error
    502,  # Bad gateway
    503,  # Service unavailable
    504   # Gateway timeout
}


def is_retryable_error(error):
    """Identify temporary errors from Google Gen AI and networking."""

    # Built-in network errors
    if isinstance(error, (TimeoutError, ConnectionError)):
        return True

    # HTTPX network and timeout errors used by the Google SDK
    if isinstance(error, httpx.TransportError):
        return True

    # Google Gen AI SDK API errors
    if isinstance(error, genai_errors.APIError):

        status_code = error.code

        if status_code == 429:
            return True

        if status_code in RETRYABLE_STATUS_CODES:
            return True

        return False

    return False


def retry_on_failure(
    max_attempts=3,
    initial_delay=1,
    backoff_factor=2
):
    """Retry temporary errors using exponential backoff."""

    if max_attempts < 1:
        raise ValueError("max_attempts must be at least 1.")

    if initial_delay < 0 or backoff_factor < 1:
        raise ValueError("Invalid retry configuration.")

    def decorator(func):

        @wraps(func)
        def wrapper(*args, **kwargs):

            delay = initial_delay

            for attempt in range(1, max_attempts + 1):

                try:
                    return func(*args, **kwargs)

                except Exception as error:

                    if not is_retryable_error(error):
                        logger.error(
                            "Non-retryable error: %s",
                            error
                        )
                        raise

                    if attempt == max_attempts:
                        logger.error(
                            "Maximum retry attempts reached: %s",
                            error
                        )
                        raise

                    logger.warning(
                        "Attempt %s failed: %s. Retrying in %s seconds.",
                        attempt,
                        error,
                        delay
                    )

                    time.sleep(delay)
                    delay *= backoff_factor

        return wrapper

    return decorator
