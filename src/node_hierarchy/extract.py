from __future__ import annotations

import re
from collections import Counter, defaultdict
from dataclasses import dataclass, field

from .text import looks_like_concept, normalize_phrase, phrase_tokens, split_sentences

DEFINITION_PATTERNS = [
    re.compile(r"\b(?P<term>[A-Za-z][A-Za-z0-9\s\-]{2,60}?)\s+is\s+(?P<def>[^.]{8,240})", re.I),
    re.compile(r"\b(?P<term>[A-Za-z][A-Za-z0-9\s\-]{2,60}?)\s+refers\s+to\s+(?P<def>[^.]{8,240})", re.I),
    re.compile(r"\b(?P<term>[A-Za-z][A-Za-z0-9\s\-]{2,60}?)\s+are\s+(?P<def>[^.]{8,240})", re.I),
]

NGRAM_MIN = 1
NGRAM_MAX = 4


@dataclass
class ConceptCandidate:
    label: str
    frequency: int = 0
    sentence_hits: set[int] = field(default_factory=set)
    definition: str | None = None


def _extract_ngrams(sentence: str) -> list[str]:
    tokens = phrase_tokens(sentence)
    ngrams: list[str] = []
    for n in range(NGRAM_MIN, NGRAM_MAX + 1):
        for i in range(0, len(tokens) - n + 1):
            gram = " ".join(tokens[i:i + n])
            if len(gram) >= 3:
                ngrams.append(gram)
    return ngrams


def extract_concepts(text: str, min_frequency: int = 2) -> tuple[list[ConceptCandidate], list[str]]:
    sentences = split_sentences(text)
    counts: Counter[str] = Counter()
    sentence_map: dict[str, set[int]] = defaultdict(set)
    definitions: dict[str, str] = {}

    for idx, sentence in enumerate(sentences):
        for pattern in DEFINITION_PATTERNS:
            for match in pattern.finditer(sentence):
                term = normalize_phrase(match.group("term"))
                definition = match.group("def").strip()
                if looks_like_concept(term):
                    definitions[term] = definition
                    counts[term] += 2
                    sentence_map[term].add(idx)

        for gram in _extract_ngrams(sentence):
            if looks_like_concept(gram):
                counts[gram] += 1
                sentence_map[gram].add(idx)

    candidates: list[ConceptCandidate] = []
    for label, freq in counts.most_common():
        if freq < min_frequency:
            continue
        if len(phrase_tokens(label)) == 1 and freq < (min_frequency + 1):
            continue
        candidates.append(
            ConceptCandidate(
                label=label,
                frequency=freq,
                sentence_hits=sentence_map[label],
                definition=definitions.get(label),
            )
        )

    return candidates, sentences
