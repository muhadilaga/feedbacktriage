from collections import Counter
from .schemas import FeedbackItem, Cluster, TriageStats


def compute_stats(raw_items: list[FeedbackItem], unique_items: list[FeedbackItem], clusters: list[Cluster]) -> TriageStats:
    sentiment: Counter = Counter()
    language: Counter = Counter()
    trend: Counter = Counter()
    for it in unique_items:
        sentiment[it.sentiment or "neutral"] += it.duplicate_count
        language[it.language or "en"] += it.duplicate_count
        if it.created_at:
            day = str(it.created_at)[:10]
            trend[day] += it.duplicate_count
    total = sum(it.duplicate_count for it in unique_items)
    neg_ratio = round(sentiment.get("negative", 0) / max(total, 1), 3)
    top = clusters[0] if clusters else None
    return TriageStats(
        total_items=len(raw_items),
        unique_items=len(unique_items),
        duplicates_merged=len(raw_items) - len(unique_items),
        sentiment_distribution=dict(sentiment),
        language_distribution=dict(language),
        negative_ratio=neg_ratio,
        top_cluster_label=top.label if top else None,
        top_cluster_priority=top.priority_score if top else 0.0,
        urgent_clusters=sum(1 for c in clusters if c.priority_tier in ("P0", "P1")),
        trend_by_date=dict(sorted(trend.items())),
    )
