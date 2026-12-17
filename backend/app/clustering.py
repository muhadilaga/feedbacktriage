import re
from collections import Counter, defaultdict
from .schemas import FeedbackItem, Cluster

STOP = set("the a an and or to of in is it ini itu yang dan di ke dari saya aplikasi app untuk dengan tidak nggak ada bisa saat".split())
TOPIC_HINTS = {
    "performance": ["lambat","slow","lemot","lag","loading","cepat"],
    "bug/error": ["bug","error","crash","gagal","broken","tidak bisa","nggak bisa"],
    "pricing": ["mahal","harga","price","expensive","bayar"],
    "ux/usability": ["susah","sulit","bingung","confusing","mudah","easy"],
    "feature request": ["fitur","feature","tambah","add","request","tolong"],
}

def _topic(text: str) -> str:
    t = text.lower()
    best, hits = "other", 0
    for topic, kws in TOPIC_HINTS.items():
        h = sum(1 for k in kws if k in t)
        if h > hits:
            best, hits = topic, h
    if hits:
        return best
    words = [w for w in re.findall(r"[a-z]{3,}", t) if w not in STOP]
    return words[0] if words else "other"

def cluster_items(items: list[FeedbackItem]) -> list[Cluster]:
    groups: dict[str, list[FeedbackItem]] = defaultdict(list)
    for it in items:
        groups[_topic(it.text)].append(it)
    clusters = []
    for i, (topic, group) in enumerate(sorted(groups.items(), key=lambda kv: -len(kv[1]))):
        breakdown = Counter(g.sentiment or "neutral" for g in group)
        neg_ratio = breakdown.get("negative", 0) / max(len(group), 1)
        priority = round(min(100.0, len(group) * 8 + neg_ratio * 60), 1)
        reason = f"{len(group)} item, {breakdown.get('negative',0)} negatif" + (" — banyak keluhan, tangani dulu" if neg_ratio >= 0.5 else "")
        clusters.append(Cluster(
            id=f"c{i+1}", label=topic,
            summary=f"{len(group)} feedback terkait {topic}.",
            item_ids=[g.id for g in group], count=len(group),
            sentiment_breakdown=dict(breakdown), priority_score=priority,
            priority_reason=reason, sample_quotes=[g.text[:160] for g in group[:3]],
        ))
    return sorted(clusters, key=lambda c: -c.priority_score)
