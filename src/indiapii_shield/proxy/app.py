"""FastAPI proxy: a local web server that wraps any LLM backend with the shield.

Run:
    uv run uvicorn indiapii_shield.proxy.app:app --port 8000

Request bodies are never logged. Uvicorn's access log only shows method,
path and status code.
"""

from __future__ import annotations

from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException, Response
from pydantic import BaseModel, Field

from indiapii_shield import __version__
from indiapii_shield.config import Settings
from indiapii_shield.llm import LLMBackend, LLMError, make_backend
from indiapii_shield.shield import ConversationNotFound, Shield
from indiapii_shield.spans import Span

MAX_CHARS = 20_000  # keeps one request from tying up NER for a long time


class EntityOut(BaseModel):
    type: str
    start: int
    end: int
    text: str
    score: float

    @classmethod
    def of(cls, s: Span) -> "EntityOut":
        return cls(type=s.entity_type.value, start=s.start, end=s.end, text=s.text, score=s.score)


class MaskIn(BaseModel):
    text: str = Field(min_length=1, max_length=MAX_CHARS)


class MaskOut(BaseModel):
    masked: str
    entities: list[EntityOut]


class ChatIn(BaseModel):
    message: str = Field(min_length=1, max_length=MAX_CHARS)
    conversation_id: str | None = None
    debug: bool = False


class DebugOut(BaseModel):
    masked_message: str  # exactly what the model received
    model_answer: str  # exactly what the model returned
    entities: list[EntityOut]


class ChatOut(BaseModel):
    conversation_id: str
    answer: str
    unknown_placeholders: list[str]
    debug: DebugOut | None = None


def create_app(backend: LLMBackend | None = None, shield: Shield | None = None,
               warm_up: bool = True) -> FastAPI:
    """Build the app. Tests pass a fake backend; normal runs read the settings."""

    @asynccontextmanager
    async def lifespan(app: FastAPI):
        if app.state.shield is None:
            app.state.shield = Shield(backend or make_backend(Settings.from_env()))
        if warm_up:
            app.state.shield.mask_only("Warm up the NER model, Priya.")  # loads spaCy once
        yield

    app = FastAPI(title="IndiaPII Shield", version=__version__, lifespan=lifespan)
    app.state.shield = shield

    @app.get("/health")
    def health() -> dict:
        return {"status": "ok", "backend": app.state.shield.backend.name,
                "conversations": len(app.state.shield)}

    @app.post("/mask", response_model=MaskOut)
    def mask(body: MaskIn) -> MaskOut:
        masked, spans = app.state.shield.mask_only(body.text)
        return MaskOut(masked=masked, entities=[EntityOut.of(s) for s in spans])

    @app.post("/chat", response_model=ChatOut)
    def chat(body: ChatIn) -> ChatOut:
        try:
            r = app.state.shield.chat(body.message, body.conversation_id)
        except ConversationNotFound:
            raise HTTPException(404, "Conversation not found or expired. Start a new one "
                                     "by leaving out conversation_id.") from None
        except LLMError as e:
            raise HTTPException(502, str(e)) from None
        debug = DebugOut(masked_message=r.masked_message, model_answer=r.model_answer,
                         entities=[EntityOut.of(s) for s in r.spans]) if body.debug else None
        return ChatOut(conversation_id=r.conversation_id, answer=r.answer,
                       unknown_placeholders=r.unknown_placeholders, debug=debug)

    @app.delete("/conversations/{conversation_id}", status_code=204)
    def end_conversation(conversation_id: str) -> Response:
        if not app.state.shield.end(conversation_id):
            raise HTTPException(404, "Conversation not found")
        return Response(status_code=204)

    return app


app = create_app()
