# IndiaPII Shield

A library and local proxy that detects personal information in LLM prompts
(with a focus on Indian identifiers), masks it with consistent placeholders
before the model sees it, and restores the real values in the answer.

**Status:** step 3 of 9 (synthetic dataset and baseline evaluation). All
data used in this project is synthetic.

## What it detects so far

| Type | Example (synthetic) | How |
|------|---------------------|-----|
| Aadhaar-style number | `2345 6789 0128` | 12 digits + Verhoeff checksum |
| PAN | `ABCPK1234F` | format + holder-type letter |
| Mobile phone | `+91 98765 43210` | +91/0 prefix, 6–9 start, common groupings |
| UPI ID | `priya.s@okaxis` | `name@handle`, higher score for known handles |
| IFSC | `SBIN0001234` | 4 letters + `0` + 6 characters |
| Email | `priya@example.com` | standard pattern |
| PIN code | `411001` | 6 digits, low confidence (no context yet) |

## Requirements

- macOS / Linux, Python 3.11 (managed by [uv](https://docs.astral.sh/uv/))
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

## Evaluate

Generate the synthetic dataset (900 examples, fixed seed) and evaluate the
regex baseline:

```bash
uv run python -m indiapii_shield.synth.generator
```

```bash
uv run python -m indiapii_shield.eval.report
```

The report is written to `reports/baseline_regex.md` (and `.json`).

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

Example:

```bash
INDIAPII_OLLAMA_MODEL=gemma3:1b uv run python -m indiapii_shield
```

Never commit API keys. Keep them in a local `.env` file (ignored by git);
see `.env.example`.
