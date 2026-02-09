# Architecture

## Objective
Convert study content into a deterministic concept graph, then derive a primary hierarchy plus secondary cross-links.

## Ingestion
- `text`: direct `.txt` input.
- `pdf`: local PDF extraction via optional `pypdf`.
- `youtube`: transcript retrieval via optional `youtube-transcript-api`.
- No API keys are required for current adapters.

## Pipeline
1. Extraction
- Split text into sentences.
- Detect definition patterns ("X is ...", "X refers to ...").
- Build frequency-ranked n-gram concept candidates.

2. Canonicalization
- Cluster near-duplicate concepts using token overlap + string similarity.
- Keep a canonical label and alias list.

3. Graph Construction
- Build typed nodes with confidence scores.
- Build weighted directed edges from sentence co-occurrence + relation pattern matches.
- Keep strongest edges for signal density.

4. Hierarchy Construction
- Select root by weighted centrality.
- Assign each node one primary parent using parent-fit scoring (edge strength + type compatibility + depth control) with cycle checks.
- Enforce a minimum root-anchor count for readability in exported mind maps.
- Preserve non-primary links as cross references.

## Exports
- `nodes.json`: node metadata, confidence, aliases.
- `edges.json`: relationship type, score, evidence snippets.
- `hierarchy.json`: tree root + cross references.
- `graph.json`: combined artifact for downstream tools, includes quality metrics.
- `graph.html`: interactive local visualization generated from `graph.json`.
- `report.md`: markdown summary of metrics, top nodes, and top edges.
- Optional schema validation checks export consistency (`--validate`).

## Benchmarking
- `tools/run_benchmarks.py` runs fixed corpus cases.
- `benchmarks/expected_metrics.json` provides regression baseline.
- Benchmark checks fail on major regressions in node count or hierarchy depth.

## Service Wrapper
- Optional FastAPI wrapper exposes `/analyze` and `/health`.
- Service is local-first and stateless; it does not persist user content by default.
