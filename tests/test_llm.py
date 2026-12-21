"""LLM adapters, tested with a fake network (httpx.MockTransport): no model needed."""

import json

import httpx
import pytest

from indiapii_shield.config import Settings
from indiapii_shield.llm import EchoBackend, HostedBackend, LLMError, OllamaBackend, make_backend

MSGS = [{"role": "user", "content": "Hello [PERSON_1]"}]


def transport(handler):
    return httpx.MockTransport(handler)


# --- Ollama ---------------------------------------------------------------

def test_ollama_sends_expected_payload_and_reads_reply():
    seen = {}

    def handler(request: httpx.Request) -> httpx.Response:
        seen["path"] = request.url.path
        seen["body"] = json.loads(request.content)
        return httpx.Response(200, json={"message": {"role": "assistant", "content": "Hi [PERSON_1]"}})

    b = OllamaBackend("http://ollama.test", "llama3.2:3b", transport=transport(handler))
    assert b.generate(MSGS) == "Hi [PERSON_1]"
    assert seen["path"] == "/api/chat"
    assert seen["body"]["model"] == "llama3.2:3b"
    assert seen["body"]["stream"] is False
    assert seen["body"]["options"]["temperature"] == 0
    assert seen["body"]["messages"] == MSGS


def test_ollama_unreachable_gives_helpful_error():
    def handler(request):
        raise httpx.ConnectError("refused", request=request)

    with pytest.raises(LLMError, match="Is it running"):
        OllamaBackend("http://ollama.test", "m", transport=transport(handler)).generate(MSGS)


def test_ollama_http_error_and_bad_json():
    with pytest.raises(LLMError, match="HTTP 404"):
        OllamaBackend("http://o.test", "m", transport=transport(
            lambda r: httpx.Response(404, text="model not found"))).generate(MSGS)
    with pytest.raises(LLMError, match="Unexpected reply"):
        OllamaBackend("http://o.test", "m", transport=transport(
            lambda r: httpx.Response(200, json={"oops": 1}))).generate(MSGS)


# --- Hosted (OpenAI-compatible) -------------------------------------------

def test_hosted_sends_bearer_key_and_reads_choice():
    seen = {}

    def handler(request: httpx.Request) -> httpx.Response:
        seen["auth"] = request.headers["authorization"]
        seen["path"] = request.url.path
        return httpx.Response(200, json={"choices": [{"message": {"content": "ok"}}]})

    b = HostedBackend("https://api.example.com/v1", "m", "test-key-not-real", transport=transport(handler))
    assert b.generate(MSGS) == "ok"
    assert seen["auth"] == "Bearer test-key-not-real"
    assert seen["path"] == "/v1/chat/completions"


def test_hosted_error_never_contains_the_key():
    b = HostedBackend("https://api.example.com/v1", "m", "test-key-not-real",
                      transport=transport(lambda r: httpx.Response(401, text="bad key test-key-not-real")))
    with pytest.raises(LLMError) as err:
        b.generate(MSGS)
    assert "test-key-not-real" not in str(err.value)


# --- Echo and factory ------------------------------------------------------

def test_echo_repeats_last_user_message_and_records_input():
    e = EchoBackend()
    assert e.generate([{"role": "system", "content": "s"}] + MSGS) == "You said: Hello [PERSON_1]"
    assert e.received[0][-1]["content"] == "Hello [PERSON_1]"


def test_make_backend_picks_by_setting():
    assert isinstance(make_backend(Settings.from_env({"INDIAPII_LLM_BACKEND": "echo"})), EchoBackend)
    assert isinstance(make_backend(Settings.from_env({})), OllamaBackend)
