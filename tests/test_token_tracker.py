
from app.core.token_tracker import TokenTracker


def main():

    tracker = TokenTracker()

    # Simulate the first API request
    tracker.add_usage(
        prompt_tokens=25,
        response_tokens=80,
        total_tokens=105
    )

    # Simulate the second API request
    tracker.add_usage(
        prompt_tokens=40,
        response_tokens=100,
        total_tokens=140
    )

    tracker.display_summary()


if __name__ == "__main__":
    main()
