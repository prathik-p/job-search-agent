# Job Search Agent

An agentic RAG system that finds new job postings, scores fit against a candidate profile using
cited evidence, and drafts tailored application material. Nothing is sent without explicit human
approval.

> **Status:** early development. The repository currently contains the project scaffold
> (services, Docker setup, configuration and module stubs). Features are being built
> incrementally; see [Roadmap](#roadmap).

## How it works

```
Gmail job alerts ─┐                         ┌─> Telegram (fit score, gaps, Approve / Skip)
Greenhouse/Lever ─┼─> n8n workflows ──POST /jobs──> Agent API (FastAPI + LangGraph)
Dashboard paste ──┘                                   │
                                                      ├─> LlamaIndex retrieval ─> Postgres + pgvector
                                                      ├─> LLM, embeddings, reranker, web search
                                                      └─> Langfuse tracing
```

1. **Intake.** n8n pulls postings on a schedule from job-alert emails and public Greenhouse /
   Lever job boards. Postings can also be pasted into the dashboard. Duplicates are collapsed by a
   hash of company, title and location.
2. **Agent run.** A LangGraph pipeline processes each job:
   `parse_jd → retrieve_evidence → score_fit → find_gaps → research_company → draft_materials → human_review → finalize`.
   Jobs below a fit threshold skip research and drafting, and the reason is recorded.
3. **Retrieval.** Resume and project write-ups are indexed with LlamaIndex into pgvector. Evidence
   is retrieved with hybrid search (vector + Postgres full-text) and reranked.
4. **Human review.** The run pauses at `human_review` using a LangGraph `interrupt` and a Postgres
   checkpointer, so it can wait for hours. It resumes on Approve, from Telegram or the dashboard.
5. **After approval.** n8n sends the email via Gmail, logs the application to Google Sheets and
   schedules a follow-up.

The core boundary: **n8n moves data** (triggers, schedules, app connections), and **the agent
API makes every decision that needs a model.** More detail in
[docs/architecture.md](docs/architecture.md).

## Tech stack

| Layer | Choice |
| --- | --- |
| Frontend | Next.js, TypeScript, Tailwind, shadcn/ui |
| Agent API | Python 3.12, FastAPI, Pydantic |
| Orchestration | LangGraph (Postgres checkpointer) |
| Ingestion and retrieval | LlamaIndex |
| Database | Postgres + pgvector (SQLAlchemy, Alembic) |
| Observability | Langfuse |
| Evals | RAGAS, pytest |
| Workflow automation | n8n (self-hosted), Zapier (one comparison flow) |
| Notifications | Telegram bot |
| Infrastructure | Docker Compose, Nginx, AWS EC2, GitHub Actions |

## Repository layout

```
job-search-agent/
├── apps/web/                 Next.js dashboard
├── services/agent/           FastAPI + LangGraph + LlamaIndex service
│   ├── app/api/routes/       HTTP endpoints (jobs, runs, retrieve, webhooks, health)
│   ├── app/agent/            LangGraph state, graph, and one module per node
│   ├── app/rag/              ingestion, chunking, retrieval
│   ├── app/integrations/     LLM, search, n8n, tracing, job sources
│   ├── app/db/               SQLAlchemy session and models
│   ├── app/schemas/          Pydantic request/response models
│   ├── evals/                labelled cases, eval scripts, results log
│   └── tests/
├── n8n/                      exported n8n workflows (JSON)
├── zapier/                   notes on the Zapier comparison flow
├── data/profile/             candidate profile corpus (git-ignored, sample included)
├── infra/                    Postgres init, Nginx config, scripts
├── docs/                     architecture notes and decision records
├── .github/workflows/        CI and deploy pipelines
├── docker-compose.yml        local development stack
└── docker-compose.prod.yml   production overrides + Nginx
```

## Getting started

### Prerequisites

- Docker Desktop (or Docker Engine + Compose v2.24+)
- Node.js 22+ and Python 3.12+ (only needed to run services outside Docker)

### Run locally

```bash
cp .env.example .env                 # set at least the Postgres and n8n values
docker compose up -d postgres        # first start enables pgvector and creates the n8n database
docker compose up -d --build         # agent on :8000, web on :3000, n8n on :5678
curl http://localhost:8000/health    # -> {"status":"ok"}
```

| Service | URL |
| --- | --- |
| Dashboard | http://localhost:3000 |
| Agent API | http://localhost:8000 (OpenAPI docs at `/docs`) |
| n8n | http://localhost:5678 |

### Configuration

All configuration is read from `.env`. See [.env.example](.env.example) for every variable,
including model provider keys, Langfuse keys, the fit threshold and the per-run token budget.

### Profile data

The agent retrieves evidence from markdown files in `data/profile/`. Real profile data is
git-ignored; a template lives in `data/profile/sample/`. See
[data/profile/README.md](data/profile/README.md).

## Common commands

| Command | Description |
| --- | --- |
| `make up` / `make down` | Start / stop the stack |
| `make build` | Rebuild and start |
| `make logs` | Tail logs |
| `make test` | Run the agent service tests |
| `make lint` | Lint the agent service with ruff |
| `make eval` | Run the retrieval eval |
| `make prod` | Start with production overrides |

## Evaluation

The system is measured against a hand-labelled set of real job descriptions: recall@k and MRR
for retrieval, agreement with human fit labels, draft faithfulness, latency, and cost per run.
Every experiment is logged in [services/agent/evals/results.md](services/agent/evals/results.md).

## Roadmap

**Week 1: foundations and RAG**
- [ ] Postgres + pgvector, tables created with Alembic
- [ ] Profile corpus and LlamaIndex ingestion pipeline (with a tsvector column for keyword search)
- [ ] JD intake: paste, URL, Greenhouse and Lever APIs
- [ ] JD parser node with structured output
- [ ] `/retrieve` endpoint
- [ ] First 30 labelled eval cases

**Week 2: the agent**
- [ ] LangGraph state, nodes and conditional fit-threshold edge
- [ ] `score_fit` with a fixed rubric and chunk citations
- [ ] `human_review` via `interrupt` + Postgres checkpointer
- [ ] Retries with backoff, per-run token budget
- [ ] Langfuse tracing, cost and latency per run
- [ ] Dashboard: job list, live run view over SSE, draft editor, Approve / Skip

**Week 3: automation and evals**
- [ ] n8n intake, review, approval and follow-up workflows
- [ ] n8n AI Agent prototype and Zapier flow for comparison
- [ ] Eval set grown to 60–100 cases; chunking, retrieval, reranking and model experiments

**Week 4: deployment and polish**
- [ ] Deploy to EC2 with Docker Compose, Nginx and HTTPS
- [ ] CI: lint, tests, 20-case eval subset, image build, deploy
- [ ] Dashboard auth and webhook shared secret
- [ ] Demo video and write-up of eval findings

## Safeguards

- No scraping of, or auto-submitting to, LinkedIn or similar sites. Intake uses alert emails,
  public ATS APIs and manual paste.
- No auto-send path: every outgoing message requires an Approve action.
- Every claim in a draft must cite a profile chunk. Drafts that fail the faithfulness check
  cannot be approved.
- Per-run token budget and a daily run cap.
