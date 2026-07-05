import asyncio

import google.generativeai as genai

from app.config import settings
from app.services.vlm.base import VLMProvider, VLMResult
from app.services.vlm.prompt import SYSTEM_INSTRUCTION, build_user_prompt


class GeminiVLM(VLMProvider):
    """Cloud VLM via Google Gemini vision (doc §3.2 / §5.2). The SDK is
    synchronous, so the blocking call runs in a thread to keep the event loop
    free for other requests."""

    name = "gemini"

    def __init__(self) -> None:
        genai.configure(api_key=settings.gemini_api_key)
        self._model = genai.GenerativeModel(
            settings.gemini_model, system_instruction=SYSTEM_INSTRUCTION
        )

    async def answer(
        self, image_bytes: bytes, question: str, context: list[str]
    ) -> VLMResult:
        prompt = build_user_prompt(question, context)

        def _call() -> str:
            response = self._model.generate_content(
                [prompt, {"mime_type": "image/jpeg", "data": image_bytes}]
            )
            return (response.text or "").strip()

        text = await asyncio.to_thread(_call)
        return VLMResult(answer=text, provider="gemini")
