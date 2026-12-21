"""Project settings, read from environment variables with safe defaults.

Every setting has a default, so the project runs with no setup at all.
To change one, set the matching environment variable, or put it in a local
`.env` file (never committed), for example:

    INDIAPII_OLLAMA_MODEL=gemma3:1b uv run python -m indiapii_shield
"""

from __future__ import annotations

import os
from dataclasses import dataclass, field
from typing import Mapping

from dotenv import load_dotenv

PREFIX = "INDIAPII_"
ALLOWED_BACKENDS = ("ollama", "hosted", "echo")


class ConfigError(ValueError):
    """Raised when an environment variable holds an invalid value."""


@dataclass(frozen=True)
class Settings:
    llm_backend: str = "ollama"
    ollama_base_url: str = "http://localhost:11434"
    ollama_model: str = "llama3.2:3b"
    request_timeout_s: float = 60.0
    ner_model: str = "en_core_web_lg"
    # Optional hosted API (any OpenAI-compatible chat completions endpoint).
    hosted_base_url: str = ""
    hosted_model: str = ""
    hosted_api_key: str = field(default="", repr=False)  # repr=False: never printed

    def public_view(self) -> dict[str, str]:
        """Settings safe to print or return from an API: the key is hidden."""
        view = {k: str(getattr(self, k)) for k in self.__dataclass_fields__}
        view["hosted_api_key"] = "set" if self.hosted_api_key else "not set"
        return view

    @classmethod
    def from_env(cls, env: Mapping[str, str] | None = None) -> "Settings":
        """Build settings from environment variables (or from a given mapping, for tests).

        When reading the real environment, a local .env file is loaded first.
        Variables already set in the shell win over the file.
        """
        if env is None:
            load_dotenv(override=False)
            env = os.environ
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

        hosted = {
            "hosted_base_url": env.get(PREFIX + "HOSTED_BASE_URL", "").rstrip("/"),
            "hosted_model": env.get(PREFIX + "HOSTED_MODEL", ""),
            "hosted_api_key": env.get(PREFIX + "HOSTED_API_KEY", ""),
        }
        if backend == "hosted":
            missing = [PREFIX + k.upper() for k, v in hosted.items() if not v]
            if missing:
                raise ConfigError(f"LLM_BACKEND=hosted needs: {', '.join(missing)}")

        return cls(
            llm_backend=backend,
            ollama_base_url=env.get(PREFIX + "OLLAMA_BASE_URL", defaults.ollama_base_url).rstrip("/"),
            ollama_model=env.get(PREFIX + "OLLAMA_MODEL", defaults.ollama_model),
            request_timeout_s=timeout,
            ner_model=env.get(PREFIX + "NER_MODEL", defaults.ner_model),
            **hosted,
        )
