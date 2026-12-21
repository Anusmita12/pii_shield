"""Local model through Ollama's HTTP API (https://github.com/ollama/ollama/blob/main/docs/api.md)."""

from __future__ import annotations

import httpx

from indiapii_shield.llm.base import LLMError, Message


class OllamaBackend:
    def __init__(self, base_url: str, model: str, timeout_s: float = 60.0,
                 transport: httpx.BaseTransport | None = None) -> None:
        self.model = model
        self.name = f"ollama:{model}"
        # `transport` lets tests replace the network with a fake one.
        self._client = httpx.Client(base_url=base_url, timeout=timeout_s, transport=transport)

    def generate(self, messages: list[Message]) -> str:
        payload = {
            "model": self.model,
            "messages": messages,
            "stream": False,
            "options": {"temperature": 0},  # repeatable answers, important for step 7
        }
        try:
            resp = self._client.post("/api/chat", json=payload)
            resp.raise_for_status()
            return resp.json()["message"]["content"]
        except httpx.ConnectError as e:
            raise LLMError("Cannot reach Ollama. Is it running? Try: brew services start ollama") from e
        except httpx.TimeoutException as e:
            raise LLMError("Ollama timed out. Try a smaller model or a longer timeout.") from e
        except httpx.HTTPStatusError as e:
            raise LLMError(f"Ollama returned HTTP {e.response.status_code}: {e.response.text[:200]}") from e
        except (KeyError, ValueError) as e:
            raise LLMError("Unexpected reply format from Ollama") from e
