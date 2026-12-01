
from abc import ABC, abstractmethod
from typing import Optional, Iterator


class LLMClient(ABC):

    @abstractmethod
    def generate(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        history: Optional[list] = None
    ) -> str:
        pass

    @abstractmethod
    def stream_generate(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        history: Optional[list] = None
    ) -> Iterator[str]:
        pass
