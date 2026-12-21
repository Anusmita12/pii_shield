from indiapii_shield.config import Settings
from indiapii_shield.llm.base import LLMBackend, LLMError, Message
from indiapii_shield.llm.echo import EchoBackend
from indiapii_shield.llm.hosted import HostedBackend
from indiapii_shield.llm.ollama import OllamaBackend


def make_backend(settings: Settings) -> LLMBackend:
    """Pick the backend named in the settings."""
    if settings.llm_backend == "ollama":
        return OllamaBackend(settings.ollama_base_url, settings.ollama_model, settings.request_timeout_s)
    if settings.llm_backend == "hosted":
        return HostedBackend(settings.hosted_base_url, settings.hosted_model,
                             settings.hosted_api_key, settings.request_timeout_s)
    if settings.llm_backend == "echo":
        return EchoBackend()
    raise ValueError(f"unknown backend {settings.llm_backend!r}")


__all__ = ["EchoBackend", "HostedBackend", "LLMBackend", "LLMError", "Message",
           "OllamaBackend", "make_backend"]
