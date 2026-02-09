from __future__ import annotations

from pathlib import Path


def write_markdown_report(graph_bundle: dict, out_path: str | Path) -> Path:
    out = Path(out_path)
    nodes = graph_bundle.get("nodes", [])
    edges = graph_bundle.get("edges", [])
    metrics = graph_bundle.get("metrics", {})

    top_nodes = sorted(nodes, key=lambda n: n.get("confidence", 0), reverse=True)[:10]
    top_edges = sorted(edges, key=lambda e: e.get("score", 0), reverse=True)[:10]

    lines: list[str] = []
    lines.append(f"# {graph_bundle.get('title', 'Node Hierarchy')} Report")
    lines.append("")
    lines.append("## Metrics")
    lines.append(f"- Node count: {metrics.get('nodeCount', len(nodes))}")
    lines.append(f"- Edge count: {metrics.get('edgeCount', len(edges))}")
    lines.append(f"- Density: {metrics.get('density', 0)}")
    lines.append(f"- Max depth: {metrics.get('maxDepth', 0)}")
    lines.append(f"- Root children: {metrics.get('rootChildren', 0)}")
    lines.append(f"- Cross references: {metrics.get('crossReferenceCount', 0)}")
    lines.append("")
    lines.append("## Top Nodes (by confidence)")
    for node in top_nodes:
        lines.append(f"- `{node.get('id')}` {node.get('label')} ({node.get('type')}), confidence={node.get('confidence')}")
    lines.append("")
    lines.append("## Top Edges (by score)")
    for edge in top_edges:
        lines.append(
            f"- `{edge.get('source')}` -> `{edge.get('target')}` [{edge.get('relationship')}], score={edge.get('score')}"
        )

    out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return out
