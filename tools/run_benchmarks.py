from __future__ import annotations

import json
from pathlib import Path

from node_hierarchy.pipeline import run_pipeline

CASES = [
    ("metabolism", "examples/metabolism_input.txt", "Metabolism"),
    ("probability", "examples/probability_input.txt", "Probability"),
]


def run() -> int:
    root = Path(__file__).resolve().parent.parent
    report: dict[str, dict] = {}

    for case_id, rel_path, title in CASES:
        text = (root / rel_path).read_text(encoding="utf-8")
        result = run_pipeline(text=text, title=title)
        report[case_id] = result.metrics

    benchmark_dir = root / "benchmarks"
    benchmark_dir.mkdir(exist_ok=True)
    latest_path = benchmark_dir / "latest_metrics.json"
    latest_path.write_text(json.dumps(report, indent=2), encoding="utf-8")

    expected_path = benchmark_dir / "expected_metrics.json"
    if not expected_path.exists():
        expected_path.write_text(json.dumps(report, indent=2), encoding="utf-8")
        print(f"Created baseline: {expected_path}")
        print(f"Latest metrics: {latest_path}")
        return 0

    expected = json.loads(expected_path.read_text(encoding="utf-8"))
    failures: list[str] = []

    for case_id, metrics in report.items():
        exp = expected.get(case_id, {})
        if metrics.get("nodeCount", 0) < max(3, int(exp.get("nodeCount", 0) * 0.8)):
            failures.append(f"{case_id}: nodeCount regressed ({metrics.get('nodeCount')} < threshold)")
        if metrics.get("maxDepth", 0) < max(2, int(exp.get("maxDepth", 0) * 0.8)):
            failures.append(f"{case_id}: maxDepth regressed ({metrics.get('maxDepth')} < threshold)")

    print(f"Latest metrics: {latest_path}")
    if failures:
        for f in failures:
            print(f"FAIL: {f}")
        return 1

    print("Benchmarks passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(run())
