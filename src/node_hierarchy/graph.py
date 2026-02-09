from __future__ import annotations

import itertools
import re
from collections import defaultdict

from .canonicalize import CanonicalConcept
from .types import Edge, Node, NodeType, RelationshipType

RELATION_PATTERNS: list[tuple[RelationshipType, re.Pattern[str], float]] = [
    ("causes", re.compile(r"\bcauses?\b|\bleads? to\b|\bresults? in\b", re.I), 0.95),
    ("causes", re.compile(r"\bactivates?\b|\bstimulates?\b|\bdrives?\b", re.I), 0.9),
    ("contrasts_with", re.compile(r"\binhibits?\b|\bsuppresses?\b", re.I), 0.88),
    ("prerequisite", re.compile(r"\brequires?\b|\bdepends? on\b|\bneeds?\b", re.I), 0.9),
    ("builds_on", re.compile(r"\bbuilds? on\b|\bbased on\b", re.I), 0.82),
    ("contrasts_with", re.compile(r"\bcontrast\b|\bwhereas\b|\bunlike\b", re.I), 0.84),
    ("similar_to", re.compile(r"\bsimilar to\b|\banalogous to\b", re.I), 0.78),
    ("applied_in", re.compile(r"\bapplied in\b|\bused in\b|\butilized in\b", re.I), 0.75),
]

DIRECTED_RELS = {"causes", "caused_by", "prerequisite", "builds_on", "applied_in"}


def classify_node_type(label: str, definition: str | None) -> NodeType:
    hay = f"{label} {definition or ''}".lower()
    if any(token in hay for token in ("law", "rule", "principle")):
        return "rule_law"
    if any(token in hay for token in ("formula", "equation", "=", "ratio")):
        return "formula"
    if any(token in hay for token in ("pathway", "mechanism", "process", "cascade")):
        return "mechanism"
    if any(token in hay for token in ("example", "case", "scenario")):
        return "example"
    if len(label.split()) <= 2:
        return "key_term"
    return "key_idea"


def _node_confidence(freq: int, span_hits: int, max_freq: int) -> float:
    freq_score = min(1.0, freq / max(1, max_freq))
    coverage = min(1.0, span_hits / 6)
    return round(0.65 * freq_score + 0.35 * coverage, 4)


def create_nodes(concepts: list[CanonicalConcept], max_nodes: int = 60) -> list[Node]:
    if not concepts:
        return []

    concepts = concepts[:max_nodes]
    max_freq = max(c.frequency for c in concepts)
    nodes: list[Node] = []

    for idx, c in enumerate(concepts):
        nodes.append(
            Node(
                id=f"node-{idx+1:03d}",
                label=c.canonical,
                type=classify_node_type(c.canonical, c.definition),
                confidence=_node_confidence(c.frequency, len(c.sentence_hits), max_freq),
                evidence_count=c.frequency,
                definition=c.definition,
                aliases=sorted(set(c.aliases) - {c.canonical}),
            )
        )

    return nodes


def _cooccurrence_score(a_hits: set[int], b_hits: set[int]) -> float:
    inter = len(a_hits & b_hits)
    if inter == 0:
        return 0.0
    union = len(a_hits | b_hits)
    return inter / max(1, union)


def _token_overlap(a: str, b: str) -> float:
    a_tokens = set(a.split())
    b_tokens = set(b.split())
    if not a_tokens or not b_tokens:
        return 0.0
    return len(a_tokens & b_tokens) / len(a_tokens | b_tokens)


def _direction_from_sentence(rel: RelationshipType, sentence: str, a: str, b: str) -> tuple[str, str]:
    a_ix = sentence.lower().find(a.lower())
    b_ix = sentence.lower().find(b.lower())
    if a_ix == -1 or b_ix == -1:
        return a, b
    if rel == "causes":
        return (a, b) if a_ix < b_ix else (b, a)
    if rel == "caused_by":
        return (b, a) if a_ix < b_ix else (a, b)
    if rel in ("builds_on", "prerequisite", "applied_in"):
        return (a, b) if a_ix < b_ix else (b, a)
    return a, b


def create_edges(concepts: list[CanonicalConcept], sentences: list[str], nodes: list[Node]) -> list[Edge]:
    label_to_concept = {c.canonical: c for c in concepts}
    active_labels = {n.label for n in nodes}
    edges: dict[tuple[str, str, str], Edge] = {}

    for a, b in itertools.combinations(sorted(active_labels), 2):
        concept_a = label_to_concept[a]
        concept_b = label_to_concept[b]
        co_score = _cooccurrence_score(concept_a.sentence_hits, concept_b.sentence_hits)
        if co_score < 0.14:
            continue

        shared_sentences = sorted(concept_a.sentence_hits & concept_b.sentence_hits)
        best_rel: RelationshipType = "similar_to"
        best_pattern = 0.0
        best_direction = (a, b)
        evidence: list[str] = []

        for sidx in shared_sentences[:5]:
            sentence = sentences[sidx]
            for rel, pat, strength in RELATION_PATTERNS:
                if pat.search(sentence):
                    if strength > best_pattern:
                        best_pattern = strength
                        best_rel = rel
                        best_direction = _direction_from_sentence(rel, sentence, a, b)
                    evidence.append(sentence[:220])

        overlap = _token_overlap(a, b)
        def_bonus = 0.08 if (concept_a.definition and concept_b.definition) else 0.0
        relation_bonus = 0.05 if best_rel in DIRECTED_RELS else 0.0
        score = round(
            min(0.99, (0.45 * co_score) + (0.30 * best_pattern) + (0.12 * overlap) + def_bonus + relation_bonus + 0.08),
            4,
        )
        if score < 0.3:
            continue

        src, dst = a, b
        if best_rel in DIRECTED_RELS:
            src, dst = best_direction

        key = (src, dst, best_rel)
        edges[key] = Edge(source=src, target=dst, relationship=best_rel, score=score, evidence=evidence[:3])

    # Keep strongest edges to avoid unreadable graph
    sorted_edges = sorted(edges.values(), key=lambda e: e.score, reverse=True)
    limited = sorted_edges[: max(20, len(nodes) * 3)]

    # Remap labels -> node ids
    label_to_id = {n.label: n.id for n in nodes}
    id_edges: list[Edge] = []
    for e in limited:
        if e.source not in label_to_id or e.target not in label_to_id:
            continue
        id_edges.append(
            Edge(
                source=label_to_id[e.source],
                target=label_to_id[e.target],
                relationship=e.relationship,
                score=e.score,
                evidence=e.evidence,
            )
        )

    return id_edges


def node_adjacency(edges: list[Edge]) -> dict[str, list[Edge]]:
    by_target: dict[str, list[Edge]] = defaultdict(list)
    for edge in edges:
        by_target[edge.target].append(edge)
    for target in by_target:
        by_target[target].sort(key=lambda e: e.score, reverse=True)
    return by_target
