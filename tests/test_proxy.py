"""HTTP endpoints, with a fake model behind them."""

import pytest
from fastapi.testclient import TestClient

from indiapii_shield.llm import EchoBackend, LLMError
from indiapii_shield.proxy.app import MAX_CHARS, create_app

MSG = "Hi, I'm Priya Sharma. My Aadhaar is 2345 6789 0128."


@pytest.fixture
def echo():
    return EchoBackend()


@pytest.fixture
def client(echo):
    with TestClient(create_app(backend=echo)) as c:  # "with" runs startup (model warm-up)
        yield c


def test_health(client):
    r = client.get("/health")
    assert r.status_code == 200 and r.json()["backend"] == "echo"


def test_mask_endpoint(client, echo):
    r = client.post("/mask", json={"text": MSG})
    body = r.json()
    assert r.status_code == 200
    assert body["masked"] == "Hi, I'm [PERSON_1]. My Aadhaar is [AADHAAR_1]."
    assert {e["type"] for e in body["entities"]} == {"PERSON", "AADHAAR"}
    assert echo.received == []  # masking never calls the model


def test_chat_restores_answer_and_hides_debug_by_default(client, echo):
    r = client.post("/chat", json={"message": MSG})
    body = r.json()
    assert r.status_code == 200
    assert body["answer"] == f"You said: {MSG}"
    assert body["debug"] is None
    assert "Priya Sharma" not in str(echo.received)


def test_chat_debug_shows_what_the_model_saw(client):
    body = client.post("/chat", json={"message": MSG, "debug": True}).json()
    assert body["debug"]["masked_message"] == "Hi, I'm [PERSON_1]. My Aadhaar is [AADHAAR_1]."
    assert body["debug"]["model_answer"].startswith("You said: Hi, I'm [PERSON_1]")


def test_conversation_continues_and_can_be_ended(client):
    cid = client.post("/chat", json={"message": MSG}).json()["conversation_id"]
    r = client.post("/chat", json={"message": "Remind Priya Sharma.", "conversation_id": cid, "debug": True})
    assert r.json()["debug"]["masked_message"] == "Remind [PERSON_1]."
    assert client.delete(f"/conversations/{cid}").status_code == 204
    assert client.post("/chat", json={"message": "hi", "conversation_id": cid}).status_code == 404
    assert client.delete(f"/conversations/{cid}").status_code == 404


def test_model_failure_is_502_with_message(echo):
    class Broken:
        name = "broken"
        def generate(self, messages):
            raise LLMError("Cannot reach Ollama. Is it running?")

    with TestClient(create_app(backend=Broken())) as c:
        r = c.post("/chat", json={"message": MSG})
    assert r.status_code == 502 and "Ollama" in r.json()["detail"]


@pytest.mark.parametrize("bad", [{"message": ""}, {"message": "x" * (MAX_CHARS + 1)}, {}])
def test_invalid_input_is_422(client, bad):
    assert client.post("/chat", json=bad).status_code == 422
