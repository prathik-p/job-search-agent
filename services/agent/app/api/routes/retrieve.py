"""Retrieval, exposed on its own for debugging and evals.

TODO endpoints:
- POST /retrieve   JD text in -> top-k profile chunks with scores (vector, keyword or hybrid)
"""

from fastapi import APIRouter

router = APIRouter()
