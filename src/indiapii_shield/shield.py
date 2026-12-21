"""The core loop, independent of HTTP: detect -> mask -> LLM -> restore.

Each conversation has its own Vault and its own MASKED history (what the
model has seen). Everything is kept in memory only, and the oldest
conversations are forgotten once there are too many.
"""

from __future__ import annotations

import threading
import uuid
from collections import OrderedDict
from dataclasses import dataclass, field
from typing import Callable

from indiapii_shield.detectors import detect
from indiapii_shield.llm.base import LLMBackend, Message
from indiapii_shield.pseudonymize import Vault
from indiapii_shield.spans import Span

# Named system prompts, compared in step 7. In a first manual check with
# llama3.2:3b, "privacy_warning" made the model REFUSE ("I can't write an
# email that includes your personal details"), and no prompt at all made it
# drop the placeholders ("a person ... another person"). "neutral" did
# neither, so it is the default. That was 2 examples, not a measurement.
SYSTEM_PROMPTS: dict[str, str | None] = {
    "neutral": (
        "Some words in the user's message are written as tokens in square brackets, "
        "such as [PERSON_1], [LOCATION_1], [PHONE_1] or [AADHAAR_1]. Use these tokens "
        "exactly as written wherever you would use that name, place or number."
    ),
    "privacy_warning": (
        "Some details in the user's messages have been replaced with placeholders "
        "such as [PERSON_1], [PHONE_1] or [AADHAAR_1]. Treat each placeholder as the "
        "real value. When you refer to one, copy the placeholder exactly as written, "
        "including the square brackets. Do not invent new placeholders and do not "
        "guess the real values."
    ),
    "none": None,
}
SYSTEM_PROMPT = SYSTEM_PROMPTS["neutral"]


class ConversationNotFound(KeyError):
    pass


@dataclass
class Conversation:
    vault: Vault = field(default_factory=Vault)
    history: list[Message] = field(default_factory=list)  # masked messages only
    lock: threading.Lock = field(default_factory=threading.Lock)


@dataclass
class ChatResult:
    conversation_id: str
    answer: str  # restored, shown to the user
    masked_message: str  # what the model saw
    model_answer: str  # what the model said (with placeholders)
    spans: list[Span]
    unknown_placeholders: list[str]


class Shield:
    def __init__(
        self,
        backend: LLMBackend,
        detector: Callable[[str], list[Span]] = detect,
        system_prompt: str | None = SYSTEM_PROMPT,
        max_conversations: int = 1000,
    ) -> None:
        self.backend = backend
        self.detector = detector
        self.system_prompt = system_prompt
        self.max_conversations = max_conversations
        self._conversations: OrderedDict[str, Conversation] = OrderedDict()
        self._lock = threading.Lock()  # protects the dictionary itself

    def _get_or_create(self, conversation_id: str | None) -> tuple[str, Conversation]:
        with self._lock:
            if conversation_id is None:
                conversation_id = uuid.uuid4().hex
                self._conversations[conversation_id] = Conversation()
                while len(self._conversations) > self.max_conversations:
                    self._conversations.popitem(last=False)  # forget the oldest
            elif conversation_id not in self._conversations:
                raise ConversationNotFound(conversation_id)
            self._conversations.move_to_end(conversation_id)
            return conversation_id, self._conversations[conversation_id]

    def end(self, conversation_id: str) -> bool:
        """Forget a conversation and its mapping. Returns False if it did not exist."""
        with self._lock:
            return self._conversations.pop(conversation_id, None) is not None

    def __len__(self) -> int:
        return len(self._conversations)

    def chat(self, message: str, conversation_id: str | None = None) -> ChatResult:
        conversation_id, conv = self._get_or_create(conversation_id)
        with conv.lock:  # one turn at a time per conversation
            spans = self.detector(message)
            masked = conv.vault.mask(message, spans)
            messages: list[Message] = []
            if self.system_prompt:
                messages.append({"role": "system", "content": self.system_prompt})
            messages += conv.history + [{"role": "user", "content": masked}]

            model_answer = self.backend.generate(messages)  # may raise LLMError

            # Only record the turn once the model has answered.
            conv.history += [{"role": "user", "content": masked},
                             {"role": "assistant", "content": model_answer}]
            restored = conv.vault.restore(model_answer)
            return ChatResult(conversation_id, restored.text, masked, model_answer,
                              spans, restored.unknown)

    def mask_only(self, text: str) -> tuple[str, list[Span]]:
        """Stateless masking for previews (nothing is remembered)."""
        spans = self.detector(text)
        return Vault().mask(text, spans), spans
