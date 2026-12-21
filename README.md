# IndiaPII Shield

A library and local proxy that detects personal information in LLM prompts
(with a focus on Indian identifiers), masks it with consistent placeholders
before the model sees it, and restores the real values in the answer.

**Status:** step 1 of 9 (skeleton, config, tests). All data used in this
project is synthetic.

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
