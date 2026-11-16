"""Agent runs.

TODO endpoints:
- POST /runs                     start a LangGraph run for a job
- GET  /runs/{run_id}            run state, fit score, gaps, drafts
- GET  /runs/{run_id}/stream     SSE stream of node steps for the dashboard
- POST /runs/{run_id}/resume     resume after human_review (approve / skip / edited drafts)
"""

from fastapi import APIRouter

router = APIRouter()
