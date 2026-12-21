"""The one interface every LLM backend implements.

The proxy only ever calls `generate(messages)`, so it never needs to know
whether the model runs locally (Ollama), behind a hosted API, or is a fake
used in tests.
"""

from __future__ import annotations

from typing import Protocol

# {"role": "system" | "user" | "assistant", "content": "..."}
Message = dict[str, str]


class LLMError(RuntimeError):
    """The backend could not produce an answer (unreachable, timeout, bad reply)."""


class LLMBackend(Protocol):
    name: str

    def generate(self, messages: list[Message]) -> str:
        """Return the assistant's reply to the conversation so far."""
        ...
