---
name: literature-search
description: Search OpenAlex for academic works and inspect public bibliographic metadata and abstracts. Use for online literature discovery, query refinement, or a documented search separate from a full review.
---

# Literature Search

Preserve the user's topic and constraints while forming focused queries with synonyms used by authors in the field. When the domain is unfamiliar, first use `review-logic` to make a provisional domain map and a source-driven search plan. Search should test the map as well as find papers that directly match the prompt.

Plan for distinct evidentiary functions where they matter:

- Direct studies that address the research question, including competing explanations and negative findings.
- Foundational work that defines central concepts, theories, methods or evaluation criteria.
- Historical or policy sources when chronology, origin, institutional authority or country significance is part of the argument.
- Contextual and adjacent work that defines practical constraints, applications or a useful method comparison.

Use the words authors use, including historical terminology, related disciplines and local-language terms. For key papers, trace references forward and backward. Check whether one database, one language, one journal family or accessible abstracts dominate the evidence. This informs targeted follow-up or a narrower claim, not artificial balancing. Do not substitute prestige, citation counts, search position or the number of retrieved results for relevance and study quality.

Search each query with the bundled OpenAlex client:

```bash
python .agents/skills/literature-review/scripts/search_openalex.py --query "<focused query>" --max-results 20
```

Save query strings, times, and result counts when the user needs a reusable search record. Deduplicate overlapping results by DOI or OpenAlex work ID. Results contain public metadata, abstracts and, where available, openly accessible PDF locations. The full review preparation workflow downloads OA PDFs from those locations for local reading. OpenAlex does not provide every paper's full text, and an OA label does not prove that a file is downloadable or supports a claim. Do not bypass access controls or describe a bounded OpenAlex search as exhaustive.

OpenAlex's no-key quota is shared by the network address and can return HTTP 429. `OPENALEX_API_KEY` may be set in the environment for a separate quota. Never expose the key in output, logs, or generated files.
