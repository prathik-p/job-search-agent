"""Builds and compiles the LangGraph.

Planned flow:
    parse_jd -> retrieve_evidence -> score_fit -> (below threshold? -> finalize)
             -> find_gaps -> research_company -> draft_materials -> human_review -> finalize

TODO:
- StateGraph with the nodes in app/agent/nodes/
- conditional edge after score_fit using settings.fit_threshold
- Postgres checkpointer so human_review can wait for hours and resume
- retries with backoff on model and tool calls
"""
