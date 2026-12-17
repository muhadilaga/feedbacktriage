export interface FeedbackItem { id: string; text: string; source?: string; language?: string; sentiment?: string; sentiment_score?: number }
export interface Cluster { id: string; label: string; summary: string; item_ids: string[]; count: number; sentiment_breakdown: Record<string, number>; priority_score: number; priority_reason: string; sample_quotes: string[] }
export interface TriageResult { analysis_id: string; created_at: string; mode: string; total_items: number; clusters: Cluster[]; items: FeedbackItem[] }
const BASE = process.env.NEXT_PUBLIC_API_BASE ?? "http://localhost:8000";
export async function analyzeText(text: string): Promise<TriageResult> {
  const r = await fetch(`${BASE}/api/analyze`, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ text }) });
  if (!r.ok) throw new Error(`Analyze gagal: ${r.status}`);
  return r.json();
}
export async function exportIssues(result: TriageResult) {
  const r = await fetch(`${BASE}/api/export/github-issues`, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(result) });
  if (!r.ok) throw new Error(`Export gagal: ${r.status}`);
  return r.json();
}
