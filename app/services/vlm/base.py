from abc import ABC, abstractmethod
from dataclasses import dataclass


@dataclass
class VLMResult:
    answer: str
    provider: str  # "gemini" | "self-hosted" | "stub"


class VLMProvider(ABC):
    """The core backend abstraction (doc §5.2). Every provider — cloud Gemini,
    a self-hosted LLaVA/Qwen-VL box, or the stub — implements this one method,
    so the client never knows (or cares) which model answered."""

    name: str = "base"

    @abstractmethod
    async def answer(
        self, image_bytes: bytes, question: str, context: list[str]
    ) -> VLMResult:
        ...
