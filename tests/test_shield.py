"""The core loop with a fake model. All values are synthetic."""

import pytest

from indiapii_shield.llm import EchoBackend, LLMError
from indiapii_shield.shield import SYSTEM_PROMPT, ConversationNotFound, Shield

MSG1 = "Hi, I'm Priya Sharma. My Aadhaar is 2345 6789 0128 and phone +91 98765 43210."
MSG2 = "Please send it to Priya Sharma on 9876543210."
REAL_VALUES = ["Priya Sharma", "2345 6789 0128", "98765 43210", "9876543210"]


@pytest.fixture
def echo():
    return EchoBackend()


def everything_sent(echo: EchoBackend) -> str:
    return " ".join(m["content"] for call in echo.received for m in call)


def test_model_never_sees_real_values_but_user_gets_them_back(echo):
    shield = Shield(echo)
    r = shield.chat(MSG1)
    sent = everything_sent(echo)
    assert not any(v in sent for v in REAL_VALUES)
    assert "[PERSON_1]" in sent and "[AADHAAR_1]" in sent and "[PHONE_1]" in sent
    assert r.answer == f"You said: {MSG1}"  # echo of the masked text, restored
    assert r.unknown_placeholders == []


def test_placeholders_consistent_across_turns_and_history_is_masked(echo):
    shield = Shield(echo)
    first = shield.chat(MSG1)
    second = shield.chat(MSG2, first.conversation_id)
    assert second.masked_message == "Please send it to [PERSON_1] on [PHONE_1]."
    last_call = echo.received[-1]
    assert [m["role"] for m in last_call] == ["system", "user", "assistant", "user"]
    assert not any(v in everything_sent(echo) for v in REAL_VALUES)


def test_system_prompt_sent_first_and_can_be_disabled(echo):
    Shield(echo).chat("hello")
    assert echo.received[-1][0] == {"role": "system", "content": SYSTEM_PROMPT}
    Shield(echo, system_prompt=None).chat("hello")
    assert echo.received[-1][0]["role"] == "user"


def test_conversations_are_isolated(echo):
    shield = Shield(echo)
    a = shield.chat("I am Priya Sharma.")
    b = shield.chat("I am Ravi Kumar.")
    assert a.conversation_id != b.conversation_id
    assert a.masked_message == "I am [PERSON_1]." and b.masked_message == "I am [PERSON_1]."
    # Each conversation restores its own value.
    assert a.answer.endswith("Priya Sharma.") and b.answer.endswith("Ravi Kumar.")


def test_unknown_conversation_raises(echo):
    with pytest.raises(ConversationNotFound):
        Shield(echo).chat("hi", "no-such-id")


def test_failed_model_call_does_not_record_the_turn():
    class Broken:
        name = "broken"
        def generate(self, messages):
            raise LLMError("down")

    echo = EchoBackend()
    shield = Shield(echo)
    cid = shield.chat("first").conversation_id
    shield.backend = Broken()
    with pytest.raises(LLMError):
        shield.chat("second", cid)
    shield.backend = echo
    shield.chat("third", cid)
    roles_and_text = [(m["role"], m["content"]) for m in echo.received[-1] if m["role"] == "user"]
    assert [t for _, t in roles_and_text] == ["first", "third"]


def test_oldest_conversation_forgotten_when_full(echo):
    shield = Shield(echo, max_conversations=2)
    first = shield.chat("one").conversation_id
    shield.chat("two")
    shield.chat("three")
    assert len(shield) == 2
    with pytest.raises(ConversationNotFound):
        shield.chat("again", first)


def test_end_forgets_mapping(echo):
    shield = Shield(echo)
    cid = shield.chat(MSG1).conversation_id
    assert shield.end(cid) is True
    assert shield.end(cid) is False


def test_mask_only_remembers_nothing(echo):
    shield = Shield(echo)
    masked, spans = shield.mask_only(MSG1)
    assert "[PERSON_1]" in masked and len(spans) >= 3
    assert len(shield) == 0 and echo.received == []
