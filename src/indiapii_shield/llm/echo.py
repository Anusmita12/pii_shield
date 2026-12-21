"""A fake backend: answers by repeating the last user message.

Useful for tests and for trying the proxy without any model. It also keeps
every message it received, so tests can check that no real PII reached it.
"""

from __future__ import annotations

from indiapii_shield.llm.base import Message


class EchoBackend:
    name = "echo"

    def __init__(self) -> None:
        self.received: list[list[Message]] = []

    def generate(self, messages: list[Message]) -> str:
        self.received.append([dict(m) for m in messages])
        last_user = next(m["content"] for m in reversed(messages) if m["role"] == "user")
        return f"You said: {last_user}"
