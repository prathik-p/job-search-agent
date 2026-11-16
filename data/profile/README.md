# Profile corpus

The candidate profile that the agent indexes and retrieves evidence from. Each file is
ingested, chunked and embedded into pgvector by the pipeline in `services/agent/app/rag/`.

Everything in this directory except this README and `sample/` is git-ignored, so personal data
stays out of the repository.

## Layout

```
data/profile/
├── resume.md
├── skills.md
└── projects/
    ├── project-one.md
    └── project-two.md
```

Files are markdown, one topic per file, written to be specific and factual so that retrieval
returns precise evidence. Project files follow the structure in
[sample/project-template.md](sample/project-template.md).
