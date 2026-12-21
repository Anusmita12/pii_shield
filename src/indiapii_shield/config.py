"""Project settings, read from environment variables with safe defaults.

Every setting has a default, so the project runs with no setup at all.
To change one, set the matching environment variable, for example:

    INDIAPII_OLLAMA_MODEL=gemma3:1b uv run python -m indiapii_shield
"""

from __future__ import annotations

import os
from dataclasses import dataclass
from typing import Mapping

PREFIX = "INDIAPII_"
ALLOWED_BACKENDS = ("ollama", "hosted")


class ConfigError(ValueError):
    """Raised when an environment variable holds an invalid value."""


@dataclass(frozen=True)
class Settings:
    llm_backend: str = "ollama"
    ollama_base_url: str = "http://localhost:11434"
    ollama_model: str = "llama3.2:3b"
    request_timeout_s: float = 60.0
    ner_model: str = "en_core_web_lg"

    @classmethod
    def from_env(cls, env: Mapping[str, str] | None = None) -> "Settings":
        """Build settings from environment variables (or from a given mapping, for tests)."""
        env = os.environ if env is None else env
        defaults = cls()

        backend = env.get(PREFIX + "LLM_BACKEND", defaults.llm_backend).strip().lower()
        if backend not in ALLOWED_BACKENDS:
            raise ConfigError(
                f"{PREFIX}LLM_BACKEND must be one of {ALLOWED_BACKENDS}, got {backend!r}"
            )

        raw_timeout = env.get(PREFIX + "REQUEST_TIMEOUT_S", str(defaults.request_timeout_s))
        try:
            timeout = float(raw_timeout)
        except ValueError:
            raise ConfigError(
                f"{PREFIX}REQUEST_TIMEOUT_S must be a number, got {raw_timeout!r}"
            ) from None
        if timeout <= 0:
            raise ConfigError(f"{PREFIX}REQUEST_TIMEOUT_S must be positive, got {timeout}")

        return cls(
            llm_backend=backend,
            ollama_base_url=env.get(PREFIX + "OLLAMA_BASE_URL", defaults.ollama_base_url).rstrip("/"),
            ollama_model=env.get(PREFIX + "OLLAMA_MODEL", defaults.ollama_model),
            request_timeout_s=timeout,
            ner_model=env.get(PREFIX + "NER_MODEL", defaults.ner_model),
        )
