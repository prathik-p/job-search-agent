"""Inbound webhooks from n8n (all require X-Webhook-Secret).

TODO endpoints:
- POST /webhooks/jobs       batch of new postings from the intake workflow
- POST /webhooks/decision   Approve / Skip from the Telegram approval workflow
"""

from fastapi import APIRouter

router = APIRouter()
