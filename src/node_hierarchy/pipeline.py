from __future__ import annotations

from .canonicalize import canonicalize
from .extract import extract_concepts
from .graph import create_edges, create_nodes
from .hierarchy import build_hierarchy
from .types import PipelineResult


def _compute_metrics(nodes_count: int, edges_count: int, hierarchy: dict) -> dict:
    quality = hierarchy.get("quality", {})
    return {
        "nodeCount": nodes_count,
        "edgeCount": edges_count,
        "density": round(edges_count / max(1, nodes_count), 4),
        "maxDepth": quality.get("maxDepth", 0),
        "rootChildren": quality.get("rootChildren", 0),
        "crossReferenceCount": quality.get("crossReferenceCount", 0),
    }


def run_pipeline(text: str, title: str = "Concept Graph Prototype") -> PipelineResult:
    candidates, sentences = extract_concepts(text, min_frequency=2)
    if len(candidates) < 3:
        candidates, sentences = extract_concepts(text, min_frequency=1)
    canon = canonicalize(candidates)
    nodes = create_nodes(canon)
    edges = create_edges(canon, sentences, nodes)
    hierarchy = build_hierarchy(title=title, nodes=nodes, edges=edges)
    metrics = _compute_metrics(nodes_count=len(nodes), edges_count=len(edges), hierarchy=hierarchy)

    return PipelineResult(
        title=title,
        nodes=nodes,
        edges=edges,
        hierarchy=hierarchy,
        metrics=metrics,
    )
