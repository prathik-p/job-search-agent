"""SQLAlchemy models.

Tables from the build plan:
- profile_documents   id, source, title, raw_text, updated_at
- profile_chunks      id, document_id, text, embedding (vector), tsv (tsvector), metadata
- jobs                id, source, external_id, url, company, title, location, raw_jd,
                      parsed_jd, dedupe_hash (unique)
- job_runs            id, job_id, thread_id, status, fit_score, gaps, cost_usd, latency_ms
- drafts              id, run_id, kind, content, edited_content, approved_at
- applications        id, job_id, status, applied_at, follow_up_at
- eval_cases          id, jd_text, relevant_chunk_ids, fit_label

LangGraph's Postgres checkpointer creates its own tables.
"""
