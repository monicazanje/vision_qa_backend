from app.config import settings
from app.core.logging import logger
from app.services.vlm.base import VLMProvider, VLMResult
from app.services.vlm.stub import StubVLM


def _build_primary() -> VLMProvider:
    """Pick the primary provider from config, degrading gracefully if the
    chosen one isn't configured."""
    if settings.vlm_provider == "selfhosted" and settings.selfhosted_vlm_url:
        from app.services.vlm.selfhosted import SelfHostedVLM

        return SelfHostedVLM(settings.selfhosted_vlm_url)
    if settings.vlm_provider == "gemini" and settings.gemini_api_key:
        from app.services.vlm.gemini import GeminiVLM

        return GeminiVLM()
    logger.warning(
        "VLM provider '%s' not configured; using stub. Set GEMINI_API_KEY.",
        settings.vlm_provider,
    )
    return StubVLM()


def _build_fallback(primary: VLMProvider) -> VLMProvider:
    """Fallback cascade (§5.2): self-hosted → Gemini → stub. If the primary is
    already Gemini/stub, fall back to the stub."""
    if primary.name != "gemini" and settings.gemini_api_key:
        from app.services.vlm.gemini import GeminiVLM

        return GeminiVLM()
    return StubVLM()


class VLMRouter:
    """Chooses the provider and applies the fallback cascade — the strong
    senior talking point in the doc (§5.2)."""

    def __init__(self) -> None:
        self._primary = _build_primary()
        self._fallback = _build_fallback(self._primary)

    async def answer(
        self, image_bytes: bytes, question: str, context: list[str]
    ) -> VLMResult:
        try:
            return await self._primary.answer(image_bytes, question, context)
        except Exception as e:  # noqa: BLE001 - resilience over strictness
            logger.error(
                "Primary VLM '%s' failed (%s); falling back to '%s'",
                self._primary.name,
                e,
                self._fallback.name,
            )
            return await self._fallback.answer(image_bytes, question, context)


_router: VLMRouter | None = None


def get_vlm_router() -> VLMRouter:
    global _router
    if _router is None:
        _router = VLMRouter()
    return _router
