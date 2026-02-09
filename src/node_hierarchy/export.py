from __future__ import annotations

import json
from dataclasses import asdict
from pathlib import Path

from .types import PipelineResult


def write_outputs(result: PipelineResult, out_dir: str | Path) -> None:
    out_path = Path(out_dir)
    out_path.mkdir(parents=True, exist_ok=True)

    nodes = [asdict(n) for n in result.nodes]
    edges = [asdict(e) for e in result.edges]

    (out_path / "nodes.json").write_text(json.dumps(nodes, indent=2), encoding="utf-8")
    (out_path / "edges.json").write_text(json.dumps(edges, indent=2), encoding="utf-8")
    (out_path / "hierarchy.json").write_text(json.dumps(result.hierarchy, indent=2), encoding="utf-8")

    graph_bundle = {
        "title": result.title,
        "nodes": nodes,
        "edges": edges,
        "hierarchy": result.hierarchy,
        "metrics": result.metrics,
    }
    (out_path / "graph.json").write_text(json.dumps(graph_bundle, indent=2), encoding="utf-8")
