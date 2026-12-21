# IndiaPII Shield

A library and local proxy that detects personal information in LLM prompts
(with a focus on Indian identifiers), masks it with consistent placeholders
before the model sees it, and restores the real values in the answer.

**Status:** step 6 of 9 (FastAPI proxy with an LLM adapter). All data used
in this project is synthetic.

## What it detects so far

| Type | Example (synthetic) | How |
|------|---------------------|-----|
| Aadhaar-style number | `2345 6789 0128` | 12 digits + Verhoeff checksum |
| PAN | `ABCPK1234F` | format + holder-type letter |
| Mobile phone | `+91 98765 43210` | +91/0 prefix, 6–9 start, common groupings |
| UPI ID | `priya.s@okaxis` | `name@handle`, higher score for known handles |
| IFSC | `SBIN0001234` | 4 letters + `0` + 6 characters |
| Email | `priya@example.com` | standard pattern |
| PIN code | `411001` | 6 digits + context (OTPs, amounts dropped) |
| Person name | `Priya Sharma` | spaCy NER (`en_core_web_lg`) |
| Place | `Pune` | spaCy NER (`en_core_web_lg`) |

Numbers that share a shape with harmless numbers (Aadhaar-style, phone,
PIN code) go through **context rules**: nearby words such as "OTP",
"order" or "₹" drop them, and "Aadhaar", "PIN" or "mobile" confirm them.
Overlapping detections are then resolved, so each character belongs to at
most one entity.

## Requirements

- macOS / Linux, Python 3.11 (managed by [uv](https://docs.astral.sh/uv/))
- About 500 MB of disk for the spaCy models (installed by `uv sync`)
- [Ollama](https://ollama.com) for the local model: `brew install ollama`,
  `brew services start ollama`, `ollama pull llama3.2:3b`

## Setup

```bash
uv sync
```

## Run

Print the version and active settings:

```bash
uv run python -m indiapii_shield
```

Detect PII in a piece of text:

```bash
uv run python -m indiapii_shield "My Aadhaar is 2345 6789 0128, call +91 98765 43210"
```

Mask a piece of text (placeholders such as `[PERSON_1]`), then restore it:

```bash
uv run python -m indiapii_shield --mask "Hi, I'm Priya Sharma from Pune. My Aadhaar is 2345 6789 0128."
```

The same value always gets the same placeholder within one conversation.
The mapping is kept only in memory. Restoring also accepts common ways a
model mangles placeholders (`[PERSON 1]`, `{PERSON_1}`, `person_1`) and
reports any placeholder it does not recognise.

## Run the proxy

Start Ollama and pull the model first (see Requirements), then:

```bash
uv run uvicorn indiapii_shield.proxy.app:app --port 8000
```

In another terminal, send a message. The model only sees placeholders, and
you get the answer back with your real values:

```bash
curl -s localhost:8000/chat -H 'content-type: application/json' -d '{"message": "I am Priya Sharma, Aadhaar 2345 6789 0128. Write one line asking my bank for a refund.", "debug": true}'
```

`"debug": true` also returns exactly what the model saw and said. To
continue a conversation, send back the returned `conversation_id`.

| Endpoint | Purpose |
|----------|---------|
| `POST /chat` | mask → model → restore (`message`, optional `conversation_id`, `debug`) |
| `POST /mask` | masking only, no model call (for previews) |
| `DELETE /conversations/{id}` | forget a conversation and its mapping |
| `GET /health` | backend name and number of open conversations |

To try it without any model, set `INDIAPII_LLM_BACKEND=echo` (the reply
repeats your masked message, restored). To use a hosted model, set
`INDIAPII_LLM_BACKEND=hosted` and the `INDIAPII_HOSTED_*` variables in a
local `.env` file. Only masked text is sent.

## Evaluate

Generate the dev set (templates used while building the rules) and the
held-out test set (different templates, never used for tuning):

```bash
uv run python -m indiapii_shield.synth.generator
```

```bash
uv run python -m indiapii_shield.synth.generator --split test
```

Evaluate every detector combination (regex only, + context, + NER, full):

```bash
uv run python -m indiapii_shield.eval.report
```

Results: `reports/comparison.md` (summary) and one report per detector and
split in `reports/`.

Check that detect → mask → restore gives back every original text:

```bash
uv run python -m indiapii_shield.eval.roundtrip
```

## Test

```bash
uv run pytest
```

## Configuration

All settings have defaults. Override them with environment variables:

| Variable | Default | Meaning |
|----------|---------|---------|
| `INDIAPII_LLM_BACKEND` | `ollama` | `ollama`, `hosted` or `echo` (fake) |
| `INDIAPII_OLLAMA_BASE_URL` | `http://localhost:11434` | where Ollama listens |
| `INDIAPII_OLLAMA_MODEL` | `llama3.2:3b` | local model name |
| `INDIAPII_REQUEST_TIMEOUT_S` | `60` | LLM request timeout in seconds |
| `INDIAPII_NER_MODEL` | `en_core_web_lg` | spaCy model for names and places (`en_core_web_sm` is smaller and weaker) |
| `INDIAPII_HOSTED_BASE_URL` | – | OpenAI-compatible API base URL (hosted backend only) |
| `INDIAPII_HOSTED_MODEL` | – | model name (hosted backend only) |
| `INDIAPII_HOSTED_API_KEY` | – | API key: put it in `.env`, never in code |

Example:

```bash
INDIAPII_OLLAMA_MODEL=gemma3:1b uv run python -m indiapii_shield
```

Never commit API keys. Keep them in a local `.env` file (ignored by git);
see `.env.example`.
