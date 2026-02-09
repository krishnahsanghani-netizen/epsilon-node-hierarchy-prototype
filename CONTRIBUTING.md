# Contributing

## Setup
```bash
python -m venv .venv
source .venv/bin/activate
pip install -e .
```

## Dev Loop
```bash
make test
make run
make bench
```

## Guidelines
- Keep the pipeline deterministic for benchmark stability.
- Add tests for any algorithmic behavior changes.
- If benchmark outputs shift for valid reasons, update `benchmarks/expected_metrics.json` in the same PR.
