import csv
import io
from .schemas import TriageResult


def result_to_csv(result: TriageResult) -> str:
    by_id = {i.id: i for i in result.items}
    buf = io.StringIO()
    w = csv.writer(buf)
    w.writerow(["cluster", "priority_tier", "priority_score", "feedback", "sentiment", "language", "duplicates", "source", "created_at"])
    for c in result.clusters:
        for iid in c.item_ids:
            it = by_id.get(iid)
            if not it:
                continue
            w.writerow([c.label, c.priority_tier, c.priority_score, it.text, it.sentiment or "", it.language or "", it.duplicate_count, it.source or "", it.created_at or ""])
    return buf.getvalue()


def result_to_markdown(result: TriageResult) -> str:
    s = result.stats
    lines = [
        f"# Laporan Triase Feedback — {result.analysis_id}",
        "",
        f"- Dibuat: {result.created_at}",
        f"- Mode: {result.mode}",
        f"- Total feedback: {result.total_items}",
    ]
    if s:
        lines += [
            f"- Item unik: {s.unique_items} (duplikat digabung: {s.duplicates_merged})",
            f"- Sentimen: {s.sentiment_distribution}",
            f"- Rasio negatif: {s.negative_ratio:.0%}",
            f"- Cluster mendesak (P0/P1): {s.urgent_clusters}",
        ]
    lines += ["", "## Cluster prioritas", ""]
    for c in result.clusters:
        lines += [
            f"### [{c.priority_tier}] {c.label} — {c.priority_score}/100",
            "",
            c.summary,
            "",
            f"- Jumlah: {c.count} item · Sentimen: {c.sentiment_breakdown}",
            f"- Alasan prioritas: {c.priority_reason}",
            f"- Aksi saran: {c.suggested_action}",
            f"- Kata kunci: {', '.join(c.keywords)}",
            "",
            "Contoh feedback:",
            *[f"> {q}" for q in c.sample_quotes],
            "",
        ]
    return "\n".join(lines)
