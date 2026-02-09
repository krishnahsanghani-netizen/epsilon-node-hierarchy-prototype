from __future__ import annotations

from typing import Any


REQUIRED_METRICS = {
    "nodeCount",
    "edgeCount",
    "density",
    "maxDepth",
    "rootChildren",
    "crossReferenceCount",
}


def validate_graph_bundle(bundle: dict[str, Any]) -> list[str]:
    errors: list[str] = []

    for key in ("title", "nodes", "edges", "hierarchy", "metrics"):
        if key not in bundle:
            errors.append(f"Missing top-level key: {key}")

    nodes = bundle.get("nodes", [])
    edges = bundle.get("edges", [])
    metrics = bundle.get("metrics", {})

    if not isinstance(nodes, list):
        errors.append("nodes must be a list")
        return errors

    node_ids = set()
    for i, node in enumerate(nodes):
        if "id" not in node or "label" not in node:
            errors.append(f"nodes[{i}] missing id/label")
            continue
        node_ids.add(node["id"])

    if not isinstance(edges, list):
        errors.append("edges must be a list")
    else:
        for i, edge in enumerate(edges):
            src = edge.get("source")
            dst = edge.get("target")
            if src not in node_ids or dst not in node_ids:
                errors.append(f"edges[{i}] references unknown nodes")

    missing_metrics = REQUIRED_METRICS - set(metrics.keys())
    for key in sorted(missing_metrics):
        errors.append(f"metrics missing key: {key}")

    if metrics.get("nodeCount") is not None and isinstance(nodes, list):
        if metrics.get("nodeCount") != len(nodes):
            errors.append("metrics.nodeCount does not match nodes length")

    if metrics.get("edgeCount") is not None and isinstance(edges, list):
        if metrics.get("edgeCount") != len(edges):
            errors.append("metrics.edgeCount does not match edges length")

    return errors
