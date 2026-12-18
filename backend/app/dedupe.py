import re
from .schemas import FeedbackItem


def _normalize(text: str) -> str:
    t = re.sub(r"[^a-z0-9 ]+", " ", text.lower())
    return " ".join(t.split())


def _tokens(text: str) -> set[str]:
    return set(_normalize(text).split())


def dedupe_items(items: list[FeedbackItem], threshold: float = 0.8) -> list[FeedbackItem]:
    """Merge exact and near-duplicate feedback (Jaccard >= threshold).

    The first occurrence is kept; duplicate_count accumulates so volume
    signals survive in clustering and priority scoring.
    """
    kept: list[FeedbackItem] = []
    kept_tokens: list[set[str]] = []
    for it in items:
        toks = _tokens(it.text)
        merged = False
        for idx, kt in enumerate(kept_tokens):
            if not toks and not kt:
                sim = 1.0
            elif not toks or not kt:
                sim = 0.0
            else:
                sim = len(toks & kt) / len(toks | kt)
            if sim >= threshold:
                kept[idx].duplicate_count += it.duplicate_count
                merged = True
                break
        if not merged:
            kept.append(it.model_copy())
            kept_tokens.append(toks)
    return kept
