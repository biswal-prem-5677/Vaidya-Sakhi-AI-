"""Model client. The service depends only on the LLM protocol so tests use a fake and the provider can change.

Configuration (environment): ANTHROPIC_API_KEY, VSAI_MODEL (model id, required: no hidden default so that
model changes are always a deliberate, evaluated decision, see docs/DEPLOYMENT.md).
"""
import os
from typing import Protocol


class LLMError(Exception):
    pass


class LLM(Protocol):
    def generate(self, system: str, messages: list) -> str: ...


class AnthropicLLM:
    def __init__(self, model: str | None = None, timeout: float = 20.0, max_tokens: int = 700, temperature: float = 0.2):
        self.model = model or os.environ.get("VSAI_MODEL")
        if not self.model:
            raise LLMError("VSAI_MODEL is not set")
        try:
            import anthropic  # imported lazily so tests and tools do not need it
        except ImportError as e:  # pragma: no cover
            raise LLMError("anthropic package not installed") from e
        self._client = anthropic.Anthropic(timeout=timeout, max_retries=1)
        self.max_tokens = max_tokens
        self.temperature = temperature

    def generate(self, system: str, messages: list) -> str:
        try:
            resp = self._client.messages.create(
                model=self.model, max_tokens=self.max_tokens, system=system, messages=messages, temperature=self.temperature)
        except Exception as e:  # noqa: BLE001 - any provider failure degrades to the safe "unavailable" message
            raise LLMError(type(e).__name__) from e
        parts = [b.text for b in resp.content if getattr(b, "type", "") == "text"]
        text = "".join(parts).strip()
        if not text:
            raise LLMError("empty reply")
        return text
