"""Shared FastAPI dependencies.

TODO:
- get_db(): yield a SQLAlchemy session per request
- verify_webhook_secret(): reject requests without a matching X-Webhook-Secret header
"""
