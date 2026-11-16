from fastapi import FastAPI

from app.api.routes import health, jobs, retrieve, runs, webhooks

app = FastAPI(title="Job Search Agent API", version="0.1.0")

app.include_router(health.router, tags=["health"])
app.include_router(jobs.router, prefix="/jobs", tags=["jobs"])
app.include_router(runs.router, prefix="/runs", tags=["runs"])
app.include_router(retrieve.router, prefix="/retrieve", tags=["retrieve"])
app.include_router(webhooks.router, prefix="/webhooks", tags=["webhooks"])

# TODO: CORS (if the browser ever calls this API directly), startup/shutdown hooks for the
# DB engine and LangGraph checkpointer, Langfuse setup.
