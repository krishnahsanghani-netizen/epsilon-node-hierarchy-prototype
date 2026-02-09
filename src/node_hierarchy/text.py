from __future__ import annotations

import re

STOPWORDS = {
    "a", "an", "and", "are", "as", "at", "be", "by", "for", "from", "has", "have",
    "in", "is", "it", "its", "of", "on", "or", "that", "the", "their", "this", "to",
    "was", "were", "will", "with", "into", "than", "then", "through", "can", "may",
}


def split_sentences(text: str) -> list[str]:
    text = re.sub(r"\s+", " ", text).strip()
    if not text:
        return []
    parts = re.split(r"(?<=[.!?])\s+", text)
    return [p.strip() for p in parts if p.strip()]


def normalize_phrase(phrase: str) -> str:
    phrase = phrase.lower().strip()
    phrase = re.sub(r"[^a-z0-9\s-]", "", phrase)
    phrase = re.sub(r"\s+", " ", phrase)
    return phrase


def phrase_tokens(phrase: str) -> list[str]:
    tokens = [t for t in normalize_phrase(phrase).split() if t and t not in STOPWORDS]
    normalized = []
    for token in tokens:
        if token.endswith("ies") and len(token) > 4:
            token = token[:-3] + "y"
        elif token.endswith("s") and len(token) > 3:
            token = token[:-1]
        normalized.append(token)
    return normalized


def looks_like_concept(phrase: str) -> bool:
    tokens = phrase_tokens(phrase)
    return 1 <= len(tokens) <= 5 and any(len(t) >= 3 for t in tokens)
