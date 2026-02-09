# Node Hierarchy Prototype

Deterministic prototype that converts study text into:
- concept nodes,
- scored relationship edges,
- a primary hierarchy with secondary cross-references.

This repo is meant for a public demo of the concept-to-node/relation/hierarchy engine.

## Positioning
This is an educational modeling tool. It borrows the idea of uncertainty scoring from FP&A/Monte Carlo-style analytics (confidence/edge weights), but it is **not** financial or investment advice.

## What It Does
1. Extracts candidate concepts from text.
2. Canonicalizes aliases and near-duplicates.
3. Infers relationship edges with scores.
4. Builds a cycle-safe hierarchy (tree) with parent-fit scoring and keeps extra links as cross refs.

## Quick Start
```bash
python -m venv .venv
source .venv/bin/activate
pip install -e .
node-hierarchy --input examples/sample_input.txt --source-type text --out outputs --title "Cell Signaling"
```
Use `--html none` to skip visualizer generation.
Use `--report none` to skip markdown report generation.
Use `--validate` to run export schema checks.
Install adapter extras when needed: `pip install -e .[ingest]`

Optional adapters:
- PDF input: `node-hierarchy --input path/to/file.pdf --source-type pdf ...`
- YouTube transcript input: `node-hierarchy --input \"https://www.youtube.com/watch?v=...\" --source-type youtube ...`

Expected artifacts:
- `outputs/nodes.json`
- `outputs/edges.json`
- `outputs/hierarchy.json`
- `outputs/graph.json`
- `outputs/graph.html`
- `outputs/report.md`

## Benchmark Harness
Run deterministic benchmark checks against fixed examples:
```bash
PYTHONPATH=src python3 tools/run_benchmarks.py
```

Files:
- `benchmarks/expected_metrics.json`: baseline quality metrics.
- `benchmarks/latest_metrics.json`: most recent run.

## Local Commands
```bash
make test
make run
make bench
```

## API Mode
Run as a local HTTP service:
```bash
pip install -e .[api]
node-hierarchy-api
```

Example request:
```bash
curl -s http://localhost:8000/analyze \
  -H "content-type: application/json" \
  -d '{"title":"Demo","text":"Signal transduction causes second messenger release."}'
```

Docker option:
```bash
docker build -t node-hierarchy-prototype .
docker run --rm -p 8000:8000 node-hierarchy-prototype
```

## Core Assumptions
- Input is plain text with enough repeated domain terms.
- Sentence-level co-occurrence is a useful weak signal for relation strength.
- Parent-fit scoring (edge strength + type compatibility + depth penalties) is a practical approximation for primary parent assignment.

## Limitations
- No deep linguistic parser or transformer embeddings yet.
- Relation typing is pattern + heuristic based.
- Hierarchy quality still depends on input clarity and term consistency.
- PDF and YouTube adapters require optional local dependencies.

## Security and Data
- No credentials or private keys should be committed.
- No customer data is required for this prototype.
- See `SECURITY.md` for baseline repo policy.

## License
MIT License. See `LICENSE`.

## Project Docs
- `docs/architecture.md` for algorithm design.
- `docs/deployment.md` for Docker/API deployment.
- `CONTRIBUTING.md` for contribution workflow.
- `ROADMAP.md` for next milestones.
- `CHANGELOG.md` for release history.
