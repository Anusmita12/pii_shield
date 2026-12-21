import pytest

from indiapii_shield import __version__
from indiapii_shield.config import ConfigError, Settings


def test_package_imports_and_has_version():
    assert __version__ == "0.1.0"


def test_defaults_when_env_is_empty():
    s = Settings.from_env({})
    assert s.llm_backend == "ollama"
    assert s.ollama_base_url == "http://localhost:11434"
    assert s.ollama_model == "llama3.2:3b"
    assert s.request_timeout_s == 60.0
    assert s.ner_model == "en_core_web_lg"


def test_env_overrides_defaults():
    s = Settings.from_env(
        {
            "INDIAPII_LLM_BACKEND": " Hosted ",
            "INDIAPII_OLLAMA_BASE_URL": "http://127.0.0.1:9999/",
            "INDIAPII_OLLAMA_MODEL": "gemma3:1b",
            "INDIAPII_REQUEST_TIMEOUT_S": "15",
            "INDIAPII_NER_MODEL": "en_core_web_sm",
            "INDIAPII_HOSTED_BASE_URL": "https://api.example.com/v1/",
            "INDIAPII_HOSTED_MODEL": "some-model",
            "INDIAPII_HOSTED_API_KEY": "test-key-not-real",
        }
    )
    assert s.llm_backend == "hosted"  # trimmed and lower-cased
    assert s.ollama_base_url == "http://127.0.0.1:9999"  # trailing slash removed
    assert s.ollama_model == "gemma3:1b"
    assert s.request_timeout_s == 15.0
    assert s.ner_model == "en_core_web_sm"
    assert s.hosted_base_url == "https://api.example.com/v1"


def test_unknown_backend_is_rejected():
    with pytest.raises(ConfigError, match="LLM_BACKEND"):
        Settings.from_env({"INDIAPII_LLM_BACKEND": "gpt"})


@pytest.mark.parametrize("bad", ["abc", "0", "-5"])
def test_bad_timeout_is_rejected(bad):
    with pytest.raises(ConfigError, match="REQUEST_TIMEOUT_S"):
        Settings.from_env({"INDIAPII_REQUEST_TIMEOUT_S": bad})


def test_settings_are_immutable():
    s = Settings.from_env({})
    with pytest.raises(AttributeError):
        s.ollama_model = "other"  # type: ignore[misc]


def test_hosted_backend_requires_url_model_and_key():
    with pytest.raises(ConfigError, match="HOSTED_API_KEY"):
        Settings.from_env({"INDIAPII_LLM_BACKEND": "hosted",
                           "INDIAPII_HOSTED_BASE_URL": "https://api.example.com/v1",
                           "INDIAPII_HOSTED_MODEL": "m"})


def test_echo_backend_allowed():
    assert Settings.from_env({"INDIAPII_LLM_BACKEND": "echo"}).llm_backend == "echo"


def test_api_key_never_shown():
    s = Settings.from_env({"INDIAPII_HOSTED_API_KEY": "test-key-not-real"})
    assert "test-key-not-real" not in repr(s)
    assert "test-key-not-real" not in str(s.public_view())
    assert s.public_view()["hosted_api_key"] == "set"
