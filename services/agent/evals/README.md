# Evals

Offline evaluation for retrieval quality and agent output.

| Path | Description |
| --- | --- |
| `cases/` | Labelled cases, one JSON or YAML file per JD: the JD text, the profile chunk ids that should be retrieved, and a fit label (`strong`, `partial` or `no`) |
| `run_retrieval_eval.py` | Recall@k and MRR for a retrieval configuration |
| `run_agent_eval.py` | Fit agreement, faithfulness, latency and cost |
| `results.md` | One row per experiment run |

A subset of 20 cases is tagged `ci` and runs in GitHub Actions. The build fails if retrieval
recall drops.

```bash
make eval
```
