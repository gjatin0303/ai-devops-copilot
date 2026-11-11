# AI DevOps Copilot

A chat-based assistant for DevOps engineers that answers infrastructure questions using the team's internal documentation, generates Terraform, explains Jenkins pipeline failures, and writes deployment documentation. Exposed as a FastAPI service and shipped as a Docker image.

## The problem

DevOps teams answer the same questions repeatedly ("how do pods get S3 access here?", "why did my pipeline fail?"), and new engineers don't know the internal standards. Generic ChatGPT answers ignore those standards. This copilot grounds answers in internal docs (RAG), remembers the conversation, and adds guardrails such as `terraform validate` on generated code.

## Features

| Endpoint | What it does |
|---|---|
| `POST /chat` | Q&A with RAG over `knowledge/` and per-session memory |
| `POST /generate/terraform` | Generates HCL following team standards, then runs `terraform fmt` + `validate` |
| `POST /explain/jenkins` | Parses the console log to find the failed stage and error lines, then explains cause and fix |
| `POST /generate/deployment-docs` | Produces a standard deployment guide |

## Architecture

```
Client ─► FastAPI ─┬─ /chat ──────► retrieve(FAISS) ─► prompt + history ─► OpenAI
                   ├─ /terraform ─► retrieve(standards) ─► OpenAI ─► terraform validate
                   ├─ /jenkins ───► regex parser (stage + error window) ─► retrieve ─► OpenAI
                   └─ /deploy-docs ─► structured prompt template ─► OpenAI
```

## Run

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements-dev.txt
cp .env.example .env     # add OpenAI key
uvicorn app.main:app --reload
pytest
```

Explain the sample failing pipeline:

```bash
python -c "import json;print(json.dumps({'console_log':open('examples/failed_jenkins_log.txt').read()}))" \
  | curl -s -X POST localhost:8000/explain/jenkins -H 'Content-Type: application/json' -d @-
```

With Docker: `docker compose up --build`. A `Jenkinsfile` is included to test, build and deploy the service.

To add knowledge, drop markdown files in `knowledge/` and delete `faiss_index/` (it is rebuilt on next start).

## Design decisions

- **Pre-parse before the LLM** (Jenkins): finding the failed stage with regex is deterministic and cheap; the LLM only explains.
- **Markdown-header chunking** keeps each chunk on one topic, which improves retrieval.
- **Generated code is validated**, not trusted.
- **Memory is trimmed** to the last N messages to bound token cost; swap `InMemoryChatMessageHistory` for Redis to scale horizontally.
