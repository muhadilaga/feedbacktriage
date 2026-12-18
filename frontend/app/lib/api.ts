export interface FeedbackItem { id: string; text: string; source?: string; created_at?: string; language?: string; sentiment?: string; sentiment_score?: number; duplicate_count: number }
export interface Cluster { id: string; label: string; summary: string; item_ids: string[]; count: number; sentiment_breakdown: Record<string, number>; priority_score: number; priority_tier: string; priority_reason: string; suggested_action: string; keywords: string[]; sample_quotes: string[] }
export interface TriageStats { total_items: number; unique_items: number; duplicates_merged: number; sentiment_distribution: Record<string, number>; language_distribution: Record<string, number>; negative_ratio: number; top_cluster_label?: string; top_cluster_priority: number; urgent_clusters: number; trend_by_date: Record<string, number> }
export interface TriageResult { analysis_id: string; created_at: string; mode: string; total_items: number; clusters: Cluster[]; items: FeedbackItem[]; stats?: TriageStats }
export interface Health { status: string; mode: string; models: { llm: string; embedding: string } }
const BASE = process.env.NEXT_PUBLIC_API_BASE ?? "http://localhost:8000";

async function jsonOrThrow(r: Response) {
  if (!r.ok) {
    let msg = `Permintaan gagal: ${r.status}`;
    try { const d = await r.json(); if (d?.detail) msg = d.detail; } catch {}
    throw new Error(msg);
  }
  return r.json();
}

export async function fetchHealth(): Promise<Health> {
  return jsonOrThrow(await fetch(`${BASE}/api/health`));
}
export async function fetchSample(): Promise<string> {
  const d = await jsonOrThrow(await fetch(`${BASE}/api/sample`));
  return d.text as string;
}
export async function analyzeText(text: string): Promise<TriageResult> {
  return jsonOrThrow(await fetch(`${BASE}/api/analyze`, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ text }) }));
}
export async function analyzeCsv(file: File): Promise<TriageResult> {
  const fd = new FormData();
  fd.append("file", file);
  return jsonOrThrow(await fetch(`${BASE}/api/analyze/csv`, { method: "POST", body: fd }));
}
export async function exportIssues(result: TriageResult) {
  return jsonOrThrow(await fetch(`${BASE}/api/export/github-issues`, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(result) }));
}
export async function downloadExport(result: TriageResult, kind: "csv" | "markdown") {
  const r = await fetch(`${BASE}/api/export/${kind}`, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(result) });
  if (!r.ok) throw new Error(`Ekspor gagal: ${r.status}`);
  const blob = await r.blob();
  const url = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url;
  a.download = kind === "csv" ? "feedbacktriage.csv" : "feedbacktriage-report.md";
  a.click();
  URL.revokeObjectURL(url);
}
