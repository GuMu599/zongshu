---
name: literature-search
description: Search OpenAlex for academic works and inspect public bibliographic metadata and abstracts. Use for online literature discovery, query refinement, or a documented search separate from a full review.
---

# Literature Search

Preserve the user's topic and constraints while forming a small set of focused queries with relevant synonyms. Search each query with the bundled OpenAlex client:

```bash
python .agents/skills/literature-review/scripts/search_openalex.py --query "<focused query>" --max-results 20
```

Save query strings, times, and result counts when the user needs a reusable search record. Deduplicate overlapping results by DOI or OpenAlex work ID. Results contain public metadata and abstracts, not verified full text. A DOI match does not prove that a paper supports a claim. Do not describe a bounded OpenAlex search as exhaustive.

OpenAlex's no-key quota is shared by the network address and can return HTTP 429. `OPENALEX_API_KEY` may be set in the environment for a separate quota. Never expose the key in output, logs, or generated files.
