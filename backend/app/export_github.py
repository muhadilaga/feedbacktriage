from .schemas import Cluster

def cluster_to_issue(cluster: Cluster) -> dict:
    body = (f"## Ringkasan\n{cluster.summary}\n\n"
            f"**Prioritas:** [{cluster.priority_tier}] {cluster.priority_score}/100 — {cluster.priority_reason}\n\n"
            f"**Aksi saran:** {cluster.suggested_action}\n\n"
            f"**Sentimen:** {cluster.sentiment_breakdown}\n\n"
            f"**Kata kunci:** {', '.join(cluster.keywords)}\n\n## Contoh feedback\n" +
            "\n".join(f"- {q}" for q in cluster.sample_quotes))
    return {"title": f"[{cluster.priority_tier}] [Feedback] {cluster.label} ({cluster.count} item)", "body": body, "labels": ["feedback", cluster.label, cluster.priority_tier.lower()]}
