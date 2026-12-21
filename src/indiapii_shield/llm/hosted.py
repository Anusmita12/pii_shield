"""Optional hosted model through any OpenAI-compatible chat completions API.

Many providers (and local servers) accept this request shape:
    POST {base_url}/chat/completions
    {"model": ..., "messages": [...]}
Only the MASKED conversation is ever sent.
"""

from __future__ import annotations

import httpx

from indiapii_shield.llm.base import LLMError, Message


class HostedBackend:
    def __init__(self, base_url: str, model: str, api_key: str, timeout_s: float = 60.0,
                 transport: httpx.BaseTransport | None = None) -> None:
        self.model = model
        self.name = f"hosted:{model}"
        self._client = httpx.Client(
            base_url=base_url,
            timeout=timeout_s,
            headers={"Authorization": f"Bearer {api_key}"},
            transport=transport,
        )

    def generate(self, messages: list[Message]) -> str:
        payload = {"model": self.model, "messages": messages, "temperature": 0}
        try:
            resp = self._client.post("/chat/completions", json=payload)
            resp.raise_for_status()
            return resp.json()["choices"][0]["message"]["content"]
        except httpx.ConnectError as e:
            raise LLMError("Cannot reach the hosted API. Check INDIAPII_HOSTED_BASE_URL.") from e
        except httpx.TimeoutException as e:
            raise LLMError("The hosted API timed out.") from e
        except httpx.HTTPStatusError as e:
            # Never echo request headers: they contain the API key.
            raise LLMError(f"Hosted API returned HTTP {e.response.status_code}") from e
        except (KeyError, IndexError, ValueError) as e:
            raise LLMError("Unexpected reply format from the hosted API") from e
