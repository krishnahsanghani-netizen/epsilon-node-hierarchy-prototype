from __future__ import annotations

from dataclasses import dataclass, field
from typing import Literal

NodeType = Literal[
    "primary",
    "key_term",
    "key_idea",
    "rule_law",
    "formula",
    "mechanism",
    "example",
    "application",
    "exception",
    "comparison",
    "cause_effect",
    "subtopic",
    "definition",
    "detail",
]

RelationshipType = Literal[
    "prerequisite",
    "builds_on",
    "contrasts_with",
    "similar_to",
    "applied_in",
    "causes",
    "caused_by",
]


@dataclass
class Node:
    id: str
    label: str
    type: NodeType
    confidence: float
    evidence_count: int = 0
    definition: str | None = None
    aliases: list[str] = field(default_factory=list)


@dataclass
class Edge:
    source: str
    target: str
    relationship: RelationshipType
    score: float
    evidence: list[str] = field(default_factory=list)


@dataclass
class HierarchyNode:
    node_id: str
    children: list["HierarchyNode"] = field(default_factory=list)


@dataclass
class PipelineResult:
    title: str
    nodes: list[Node]
    edges: list[Edge]
    hierarchy: dict
    metrics: dict
