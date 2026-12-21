# IndiaPII Shield

A library and local proxy that detects personal information in LLM prompts
(with a focus on Indian identifiers), masks it with consistent placeholders
before the model sees it, and restores the real values in the answer.

**Status:** step 5 of 9 (pseudonymize and restore). All data used in this
project is synthetic.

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
- [Ollama](https://ollama.com) for the local model (needed from step 6)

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
| `INDIAPII_LLM_BACKEND` | `ollama` | `ollama` or `hosted` |
| `INDIAPII_OLLAMA_BASE_URL` | `http://localhost:11434` | where Ollama listens |
| `INDIAPII_OLLAMA_MODEL` | `llama3.2:3b` | local model name |
| `INDIAPII_REQUEST_TIMEOUT_S` | `60` | LLM request timeout in seconds |
| `INDIAPII_NER_MODEL` | `en_core_web_lg` | spaCy model for names and places (`en_core_web_sm` is smaller and weaker) |

Example:

```bash
INDIAPII_OLLAMA_MODEL=gemma3:1b uv run python -m indiapii_shield
```

Never commit API keys. Keep them in a local `.env` file (ignored by git);
see `.env.example`.
