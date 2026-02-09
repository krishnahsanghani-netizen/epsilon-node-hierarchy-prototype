from __future__ import annotations

from dataclasses import dataclass
from difflib import SequenceMatcher

from .extract import ConceptCandidate
from .text import phrase_tokens


@dataclass
class CanonicalConcept:
    canonical: str
    aliases: list[str]
    frequency: int
    sentence_hits: set[int]
    definition: str | None


def _token_jaccard(a: str, b: str) -> float:
    sa, sb = set(phrase_tokens(a)), set(phrase_tokens(b))
    if not sa or not sb:
        return 0.0
    return len(sa & sb) / len(sa | sb)


def _char_similarity(a: str, b: str) -> float:
    return SequenceMatcher(a=a, b=b).ratio()


def canonicalize(candidates: list[ConceptCandidate]) -> list[CanonicalConcept]:
    clusters: list[CanonicalConcept] = []

    for c in candidates:
        best_ix = -1
        best_score = 0.0

        for ix, cluster in enumerate(clusters):
            token_score = _token_jaccard(c.label, cluster.canonical)
            char_score = _char_similarity(c.label, cluster.canonical)
            score = max(token_score, char_score)
            if score > best_score:
                best_score = score
                best_ix = ix

        if best_ix >= 0 and best_score >= 0.86:
            target = clusters[best_ix]
            target.aliases.append(c.label)
            target.frequency += c.frequency
            target.sentence_hits.update(c.sentence_hits)
            if not target.definition and c.definition:
                target.definition = c.definition
            if len(phrase_tokens(c.label)) > len(phrase_tokens(target.canonical)):
                target.canonical = c.label
        else:
            clusters.append(
                CanonicalConcept(
                    canonical=c.label,
                    aliases=[c.label],
                    frequency=c.frequency,
                    sentence_hits=set(c.sentence_hits),
                    definition=c.definition,
                )
            )

    return sorted(clusters, key=lambda c: c.frequency, reverse=True)
