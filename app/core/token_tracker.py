
class TokenTracker:
    """
    Track token usage across chatbot requests.
    """

    def __init__(self):
        self.total_prompt_tokens = 0
        self.total_response_tokens = 0
        self.total_tokens = 0
        self.request_count = 0

    def add_usage(
        self,
        prompt_tokens: int = 0,
        response_tokens: int = 0,
        total_tokens: int = 0
    ):
        self.total_prompt_tokens += prompt_tokens
        self.total_response_tokens += response_tokens
        self.total_tokens += total_tokens
        self.request_count += 1

    def get_summary(self):
        return {
            "prompt_tokens": self.total_prompt_tokens,
            "response_tokens": self.total_response_tokens,
            "total_tokens": self.total_tokens,
            "request_count": self.request_count
        }

    def get_usage(self):
        return self.get_summary()

    def display_summary(self):
        usage = self.get_summary()

        print("\n========== TOKEN USAGE SUMMARY ==========")
        print(f"API Requests:    {usage['request_count']}")
        print(f"Prompt Tokens:   {usage['prompt_tokens']}")
        print(f"Response Tokens: {usage['response_tokens']}")
        print(f"Total Tokens:    {usage['total_tokens']}")
        print("=========================================")

    def display_usage(self):
        self.display_summary()

    def reset(self):
        self.total_prompt_tokens = 0
        self.total_response_tokens = 0
        self.total_tokens = 0
        self.request_count = 0
