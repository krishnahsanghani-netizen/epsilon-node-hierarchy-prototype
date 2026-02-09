from __future__ import annotations

from collections import defaultdict

from .types import Edge, HierarchyNode, Node

TYPE_COMPATIBILITY: dict[str, set[str]] = {
    "primary": {"key_idea", "subtopic", "mechanism", "rule_law", "formula"},
    "key_idea": {"key_idea", "key_term", "mechanism", "rule_law", "formula", "example", "application", "detail"},
    "subtopic": {"key_idea", "key_term", "mechanism", "rule_law", "formula", "example", "application", "detail"},
    "mechanism": {"detail", "application", "example", "key_term"},
    "rule_law": {"exception", "example", "application", "detail", "key_term"},
    "formula": {"key_term", "application", "example", "detail"},
    "key_term": {"detail", "example"},
}


def _centrality(nodes: list[Node], edges: list[Edge]) -> dict[str, float]:
    scores = {n.id: 0.0 for n in nodes}
    for e in edges:
        scores[e.source] += e.score
        scores[e.target] += e.score * 0.7
    return scores


def _would_create_cycle(parent: str, child: str, parents: dict[str, str | None]) -> bool:
    current = parent
    while current is not None:
        if current == child:
            return True
        current = parents.get(current)
    return False


def _parent_fit_score(parent: Node, child: Node, edge: Edge | None, parent_depth: int, max_depth: int) -> float:
    base = edge.score if edge else 0.2
    compat = child.type in TYPE_COMPATIBILITY.get(parent.type, set())
    compat_bonus = 0.15 if compat else 0.0
    depth_penalty = 0.05 * max(0, parent_depth - 2)
    leaf_penalty = 0.12 if parent_depth + 1 >= max_depth else 0.0
    confidence_bonus = 0.08 * parent.confidence
    return base + compat_bonus + confidence_bonus - depth_penalty - leaf_penalty


def build_hierarchy(
    title: str,
    nodes: list[Node],
    edges: list[Edge],
    max_depth: int = 5,
    min_root_children: int = 3,
) -> dict:
    if not nodes:
        return {
            "title": title,
            "root": {"nodeId": "root", "children": []},
            "crossReferences": [],
        }

    centrality = _centrality(nodes, edges)
    root = max(nodes, key=lambda n: (centrality[n.id], n.confidence))

    parent_candidates: dict[str, list[Edge]] = defaultdict(list)
    for edge in edges:
        parent_candidates[edge.target].append(edge)

    for node_id in parent_candidates:
        parent_candidates[node_id].sort(key=lambda e: e.score, reverse=True)

    parents: dict[str, str | None] = {n.id: None for n in nodes}
    depths: dict[str, int] = {root.id: 0}

    # Assign parents greedily by strongest incoming edge.
    for node in sorted(nodes, key=lambda n: centrality[n.id], reverse=True):
        if node.id == root.id:
            continue

        assigned = False
        node_candidates = parent_candidates.get(node.id, [])
        if not node_candidates:
            # Fallback candidate set: highest centrality nodes (excluding self).
            node_candidates = [
                Edge(source=maybe.id, target=node.id, relationship="builds_on", score=0.2)
                for maybe in sorted(nodes, key=lambda n: centrality[n.id], reverse=True)[:8]
                if maybe.id != node.id
            ]

        ranked: list[tuple[float, str, Edge]] = []
        node_by_id = {n.id: n for n in nodes}
        for cand in node_candidates:
            p = cand.source
            parent_depth = depths.get(p, 0)
            if parent_depth + 1 > max_depth:
                continue
            if _would_create_cycle(p, node.id, parents):
                continue
            parent_node = node_by_id.get(p)
            if parent_node is None:
                continue
            fit = _parent_fit_score(parent_node, node, cand, parent_depth, max_depth)
            ranked.append((fit, p, cand))

        if ranked:
            ranked.sort(key=lambda t: t[0], reverse=True)
            _, chosen_parent, _ = ranked[0]
            parents[node.id] = chosen_parent
            depths[node.id] = depths.get(chosen_parent, 0) + 1
            assigned = True

        if not assigned:
            parents[node.id] = root.id
            depths[node.id] = 1

    children_by_parent: dict[str, list[str]] = defaultdict(list)
    for node in nodes:
        if node.id == root.id:
            continue
        parent = parents[node.id] or root.id
        children_by_parent[parent].append(node.id)

    for parent_id in children_by_parent:
        children_by_parent[parent_id].sort(key=lambda nid: centrality[nid], reverse=True)

    # Quality guard: keep enough top-level anchors for readability.
    root_children = children_by_parent.get(root.id, [])
    if len(root_children) < min_root_children and len(nodes) > 4:
        needed = min_root_children - len(root_children)
        movable = [
            n.id
            for n in sorted(nodes, key=lambda n: centrality[n.id], reverse=True)
            if n.id != root.id and parents.get(n.id) not in (None, root.id)
        ]
        moved = 0
        for node_id in movable:
            old_parent = parents.get(node_id)
            if old_parent is None:
                continue
            if node_id in children_by_parent.get(old_parent, []):
                children_by_parent[old_parent].remove(node_id)
            parents[node_id] = root.id
            children_by_parent[root.id].append(node_id)
            depths[node_id] = 1
            moved += 1
            if moved >= needed:
                break

        children_by_parent[root.id].sort(key=lambda nid: centrality[nid], reverse=True)

    def to_tree(node_id: str) -> HierarchyNode:
        return HierarchyNode(
            node_id=node_id,
            children=[to_tree(child_id) for child_id in children_by_parent.get(node_id, [])],
        )

    tree = to_tree(root.id)
    primary_pairs = {(p, c) for c, p in parents.items() if p}
    depth_values = sorted(depths.values())
    max_real_depth = max(depth_values) if depth_values else 0

    cross_refs = [
        {
            "source": e.source,
            "target": e.target,
            "relationship": e.relationship,
            "score": e.score,
        }
        for e in edges
        if (e.source, e.target) not in primary_pairs
    ]

    def to_dict(node: HierarchyNode) -> dict:
        return {
            "nodeId": node.node_id,
            "children": [to_dict(c) for c in node.children],
        }

    return {
        "title": title,
        "root": to_dict(tree),
        "quality": {
            "maxDepth": max_real_depth,
            "rootChildren": len(children_by_parent.get(root.id, [])),
            "connectedNodes": len(nodes),
            "primaryEdges": len(primary_pairs),
            "crossReferenceCount": len(cross_refs),
        },
        "crossReferences": sorted(cross_refs, key=lambda x: x["score"], reverse=True)[:120],
    }
