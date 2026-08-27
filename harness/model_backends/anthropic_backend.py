"""
Backend for Anthropic API models (e.g. claude-haiku-4-5-20251001).

Requires `ANTHROPIC_API_KEY` in the environment. The `anthropic` package is
only imported lazily inside methods so the rest of the harness (and
--dry-run) works fine on a machine that hasn't installed it.
"""
from __future__ import annotations

import os
import time

from .base import BackendResponse, BackendError


class AnthropicBackend:
    name = "anthropic"

    def __init__(self, model_id: str, api_key: str | None = None):
        self.model_id = model_id
        self.api_key = api_key or os.environ.get("ANTHROPIC_API_KEY")

    def is_available(self) -> tuple[bool, str]:
        if not self.api_key:
            return False, "ANTHROPIC_API_KEY not set in environment"
        try:
            import anthropic  # noqa: F401
        except ImportError:
            return False, "anthropic package not installed (pip install anthropic)"
        return True, "ok"

    def generate(self, system_prompt: str, user_prompt: str, *, temperature: float = 0.0,
                 max_tokens: int = 1024, response_schema: dict | None = None) -> BackendResponse:
        try:
            import anthropic
        except ImportError as e:
            raise BackendError("anthropic package not installed (pip install anthropic)") from e

        client = anthropic.Anthropic(api_key=self.api_key)
        # Anthropic API has no native JSON-schema-constrained decoding mode;
        # the schema (if any) is instead folded into the prompt by
        # harness/mitigations/schema_constrained.py before this is called.
        t0 = time.time()
        try:
            resp = client.messages.create(
                model=self.model_id,
                max_tokens=max_tokens,
                temperature=temperature,
                system=system_prompt,
                messages=[{"role": "user", "content": user_prompt}],
            )
        except Exception as e:  # noqa: BLE001
            raise BackendError(f"Anthropic call failed for model={self.model_id}: {e}") from e
        latency = time.time() - t0

        text = "".join(block.text for block in resp.content if getattr(block, "type", "") == "text")
        usage = {
            "input_tokens": getattr(resp.usage, "input_tokens", None),
            "output_tokens": getattr(resp.usage, "output_tokens", None),
        }
        return BackendResponse(
            raw_text=text, model_id=self.model_id, backend_name=self.name,
            latency_seconds=latency, usage=usage, simulated=False,
        )
