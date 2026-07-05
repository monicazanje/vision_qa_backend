import base64

import httpx

from app.services.vlm.base import VLMProvider, VLMResult
from app.services.vlm.prompt import build_user_prompt


class SelfHostedVLM(VLMProvider):
    """Optional provider (doc §5.6) that calls your own GPU-served model
    (LLaVA / Qwen-VL / MiniCPM-V) over an internal HTTP endpoint. Expected to
    accept {question, image_b64} and return {answer}. Adjust to your server's
    contract."""

    name = "self-hosted"

    def __init__(self, url: str) -> None:
        self._url = url

    async def answer(
        self, image_bytes: bytes, question: str, context: list[str]
    ) -> VLMResult:
        payload = {
            "prompt": build_user_prompt(question, context),
            "image_b64": base64.b64encode(image_bytes).decode(),
        }
        async with httpx.AsyncClient(timeout=30) as client:
            resp = await client.post(self._url, json=payload)
            resp.raise_for_status()
            data = resp.json()
        return VLMResult(answer=str(data.get("answer", "")).strip(), provider="self-hosted")
