from app.services.vlm.base import VLMProvider, VLMResult


class StubVLM(VLMProvider):
    """A keyless, offline provider so the API runs end-to-end before you wire
    up Gemini. Also serves as the last-resort fallback in the router."""

    name = "stub"

    async def answer(
        self, image_bytes: bytes, question: str, context: list[str]
    ) -> VLMResult:
        seen = f" I can see: {', '.join(context)}." if context else ""
        answer = (
            f"(stub answer) You asked: \"{question}\".{seen} "
            "Set GEMINI_API_KEY to get real Vision-Language answers."
        )
        return VLMResult(answer=answer, provider="stub")
