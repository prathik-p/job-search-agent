# Migrations

The application schema is managed with Alembic. Migrations have not been initialized yet.

## Initial setup

```bash
docker compose exec agent alembic init migrations
```

This creates `alembic.ini` and `migrations/env.py`. Then:

1. In `env.py`, set `sqlalchemy.url` from `app.config.get_settings().database_url`.
2. Set `target_metadata` to `Base.metadata` from `app.db.models`.
3. Generate the first revision: `alembic revision --autogenerate -m "initial tables"`.
4. Apply it: `alembic upgrade head`.

## Vector table ownership

LlamaIndex's `PGVectorStore` can create its own table. Whether that table is owned by Alembic or
by LlamaIndex is recorded as a decision in `docs/decisions/`.
