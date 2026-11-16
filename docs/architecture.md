# Architecture

## Overview

```
                ┌──────────────────┐   ┌──────────────────┐
                │ Gmail job alerts │   │ Greenhouse/Lever │
                └────────┬─────────┘   └────────┬─────────┘
                         └──────────┬───────────┘
                                    v
                    ┌───────────────────────────────┐      ┌──────────────┐
                    │ n8n workflows (self-hosted)   │<────>│ Telegram bot │
                    │ fetch, dedupe, call the agent │      │ Approve/Skip │
                    └───────────────┬───────────────┘      └──────────────┘
                                    │ POST /jobs, results back
                                    v
┌───────────────────┐   ┌───────────────────────────────┐      ┌───────────────────┐
│ Next.js dashboard │<─>│ Agent API: FastAPI + LangGraph│─────>│ LLM + search APIs │
└───────────────────┘   └───────┬───────────────┬───────┘      └───────────────────┘
                                │               │ retrieval
                                v               v
                    ┌──────────────────┐   ┌──────────────────┐
                    │ Postgres +       │<──│ LlamaIndex       │
                    │ pgvector         │   │ ingest, retrieve │
                    └──────────────────┘   └──────────────────┘
```

Everything except the job sources, Telegram and the model APIs runs in Docker Compose on a
single host.

## Boundary

- **n8n** owns triggers, schedules and app connections (Gmail, Telegram, Google Sheets).
- **The agent API** owns every decision that needs a model.

## Components

**Agent API** (`services/agent`). A FastAPI service that accepts jobs, runs the LangGraph agent,
exposes run state and drafts, and streams node progress over server-sent events. It owns the
database schema (SQLAlchemy + Alembic).

**Agent graph** (`services/agent/app/agent`). Nodes run in this order:

```
parse_jd → retrieve_evidence → score_fit ─┬─> find_gaps → research_company → draft_materials → human_review → finalize
                                          └─> finalize   (fit below FIT_THRESHOLD: skip and record reason)
```

`human_review` uses a LangGraph `interrupt`. State is persisted by a Postgres checkpointer, keyed
by `job_runs.thread_id`, so a run can be resumed hours later.

**Retrieval** (`services/agent/app/rag`). A LlamaIndex ingestion pipeline loads the profile
corpus, chunks and embeds it, and writes it to pgvector. Each chunk also has a `tsvector` column,
so hybrid search (vector + full-text, merged with reciprocal rank fusion) runs in one database.
A reranker orders the final top-k.

**Dashboard** (`apps/web`). A Next.js app with a job list, a live run view, a draft editor and
Approve / Skip actions. It reaches the agent API through a server-side proxy route
(`/api/agent/[...path]`).

**n8n** (`n8n/`). Intake, review notification, approval and follow-up workflows. See
[n8n/README.md](../n8n/README.md).

## Data model

| Table | Key columns | Purpose |
| --- | --- | --- |
| `profile_documents` | id, source, title, raw_text, updated_at | Resume, portfolio pages, project write-ups |
| `profile_chunks` | id, document_id, text, embedding, tsv, metadata | Retrieval units for vector and keyword search |
| `jobs` | id, source, external_id, url, company, title, location, raw_jd, parsed_jd, dedupe_hash (unique) | One row per posting |
| `job_runs` | id, job_id, thread_id, status, fit_score, gaps, cost_usd, latency_ms | One agent run, linked to its checkpoint |
| `drafts` | id, run_id, kind, content, edited_content, approved_at | Generated material plus human edits |
| `applications` | id, job_id, status, applied_at, follow_up_at | Application tracker |
| `eval_cases` | id, jd_text, relevant_chunk_ids, fit_label | Hand-labelled ground truth |

- `dedupe_hash` is a hash of lowercase company + title + location, so the same role posted on
  two boards collapses to one row.
- `edited_content` is kept separate from `content`, so the difference between the generated
  draft and the sent version can be used as eval data.

LangGraph creates its own checkpoint tables alongside these.

## Deployment

| Service | Exposed as | Notes |
| --- | --- | --- |
| web | `app.<domain>` | Behind dashboard auth |
| agent | `api.<domain>` | Webhooks require the `X-Webhook-Secret` header |
| n8n | `n8n.<domain>` | Basic auth; separate Postgres database |
| postgres | internal only | Port 5432 is never exposed |
| nginx | 80, 443 | Reverse proxy, Let's Encrypt certificates |

## Decisions

Architecture decision records live in [decisions/](decisions/).
