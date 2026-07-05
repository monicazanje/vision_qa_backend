"""Structured multimodal prompt construction (doc §5.4).

Passing the on-device detection labels as hints improves grounding and reduces
hallucination.
"""

SYSTEM_INSTRUCTION = (
    "You are a concise visual assistant. Answer only about what is visible in "
    "the image. If you are unsure, say so briefly."
)


def build_user_prompt(question: str, context: list[str]) -> str:
    hints = f" Detected objects (hints): {', '.join(context)}." if context else ""
    return f"Question: {question}.{hints}"
