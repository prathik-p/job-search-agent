"""Job postings.

TODO endpoints:
- POST /jobs           create a job from text, a URL or a source payload; dedupe on dedupe_hash
- GET  /jobs           list jobs with their latest run status and fit score
- GET  /jobs/{job_id}  one job with parsed JD and runs
"""

from fastapi import APIRouter

router = APIRouter()
