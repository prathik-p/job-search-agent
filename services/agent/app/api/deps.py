"""Shared FastAPI dependencies.

TODO:
- get_db(): yield a SQLAlchemy session per request
- verify_webhook_secret(): reject requests without a matching X-Webhook-Secret header
"""
from collections.abc import Iteratorfrom
from typing import Annotated

from fastapi import Depends
from sqlalchemy.orm import Session

from app.db.session import SessionLocal

def get_db() -> Iterator[Session]:
    with SessionLocal() as db:
        yield db

DB = Annotated[Session, Depends(get_db)]