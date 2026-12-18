"use client";
import { useEffect, useMemo, useRef, useState } from "react";
import { analyzeCsv, analyzeText, downloadExport, exportIssues, fetchHealth, fetchSample, type TriageResult } from "./lib/api";
import ClusterCard from "./components/ClusterCard";

const FALLBACK_SAMPLE = `Aplikasi lambat banget saat loading, tolong diperbaiki
Login sering error, gagal masuk terus
Fitur export-nya bagus, cepat dan mudah
Harga langganan terasa mahal untuk tim kecil
Tolong tambah fitur dark mode
Crash lagi saat upload file besar, data saya hilang`;

export default function Page() {
  const [text, setText] = useState(FALLBACK_SAMPLE);
  const [result, setResult] = useState<TriageResult | null>(null);
  const [issues, setIssues] = useState<string>("");
  const [busy, setBusy] = useState(false);
  const [err, setErr] = useState("");
  const [mode, setMode] = useState<string>("");
  const [query, setQuery] = useState("");
  const [tierFilter, setTierFilter] = useState("all");
  const fileRef = useRef<HTMLInputElement>(null);

  useEffect(() => {
    fetchHealth().then((h) => setMode(h.mode)).catch(() => setMode(""));
  }, []);

  async function run(fn: () => Promise<TriageResult>) {
    setBusy(true); setErr(""); setIssues("");
    try { setResult(await fn()); } catch (e) { setErr(e instanceof Error ? e.message : "Gagal"); } finally { setBusy(false); }
  }
  async function loadSample() {
    try { setText(await fetchSample()); } catch { setText(FALLBACK_SAMPLE); }
  }
  async function doExport() {
    if (!result) return;
    try {
      const data = await exportIssues(result);
      setIssues(JSON.stringify(data.issues, null, 2));
    } catch (e) { setErr(e instanceof Error ? e.message : "Ekspor gagal"); }
  }

  const itemsById = useMemo(() => new Map((result?.items ?? []).map((i) => [i.id, i])), [result]);
  const visibleClusters = useMemo(() => {
    if (!result) return [];
    const q = query.trim().toLowerCase();
    return result.clusters.filter((c) => {
      if (tierFilter !== "all" && c.priority_tier !== tierFilter) return false;
      if (!q) return true;
      const hay = `${c.label} ${c.summary} ${c.keywords.join(" ")} ${c.sample_quotes.join(" ")}`.toLowerCase();
      return hay.includes(q);
    });
  }, [result, query, tierFilter]);

  const stats = result?.stats;
  const sentimentTotal = stats ? Math.max(1, Object.values(stats.sentiment_distribution).reduce((a, b) => a + b, 0)) : 1;

  return (
    <main className="mx-auto max-w-4xl p-6">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <h1 className="text-3xl font-bold">FeedbackTriage</h1>
        {mode && (
          <span className={`rounded-full px-2.5 py-1 text-xs font-medium ${mode === "fireworks" ? "bg-orange-100 text-orange-800" : "bg-slate-100 text-slate-600"}`}>
            Mode: {mode === "fireworks" ? "Fireworks AI" : "local-fallback"}
          </span>
        )}
      </div>
      <p className="mt-1 text-slate-600">Tempel atau unggah feedback pengguna — dikelompokkan per tema, dibaca sentimennya (ID/EN), diberi skor prioritas dan aksi saran. Mode Fireworks aktif bila API key terpasang; tanpa key berjalan local-fallback.</p>

      <section className="mt-6 rounded-xl bg-white p-4 shadow-sm ring-1 ring-slate-200">
        <label className="text-sm font-medium">Feedback (satu per baris)</label>
        <textarea className="mt-2 h-44 w-full rounded-lg border border-slate-300 p-3 text-sm" value={text} onChange={(e) => setText(e.target.value)} />
        <div className="mt-3 flex flex-wrap gap-2">
          <button onClick={() => run(() => analyzeText(text))} disabled={busy} className="rounded-lg bg-slate-900 px-4 py-2 text-sm font-medium text-white disabled:opacity-50">{busy ? "Menganalisis…" : "Analyze"}</button>
          <button onClick={loadSample} className="rounded-lg bg-white px-4 py-2 text-sm font-medium ring-1 ring-slate-300">Muat data contoh</button>
          <button onClick={() => fileRef.current?.click()} className="rounded-lg bg-white px-4 py-2 text-sm font-medium ring-1 ring-slate-300">Unggah CSV</button>
          <input ref={fileRef} type="file" accept=".csv,text/csv" className="hidden" onChange={(e) => { const f = e.target.files?.[0]; if (f) run(() => analyzeCsv(f)); e.target.value = ""; }} />
        </div>
        {err && <p className="mt-2 text-sm text-red-600">{err} — pastikan backend jalan di port 8000.</p>}
      </section>

      {result && stats && (
        <section className="mt-6 grid grid-cols-2 gap-3 sm:grid-cols-4">
          <div className="rounded-xl bg-white p-3 shadow-sm ring-1 ring-slate-200"><p className="text-xs text-slate-500">Total feedback</p><p className="text-xl font-bold">{stats.total_items}</p><p className="text-xs text-slate-500">{stats.unique_items} unik · {stats.duplicates_merged} duplikat digabung</p></div>
          <div className="rounded-xl bg-white p-3 shadow-sm ring-1 ring-slate-200"><p className="text-xs text-slate-500">Rasio negatif</p><p className="text-xl font-bold">{Math.round(stats.negative_ratio * 100)}%</p><p className="text-xs text-slate-500">{stats.sentiment_distribution.negative ?? 0} negatif · {stats.sentiment_distribution.positive ?? 0} positif</p></div>
          <div className="rounded-xl bg-white p-3 shadow-sm ring-1 ring-slate-200"><p className="text-xs text-slate-500">Prioritas teratas</p><p className="text-xl font-bold capitalize">{stats.top_cluster_label ?? "-"}</p><p className="text-xs text-slate-500">skor {stats.top_cluster_priority}/100</p></div>
          <div className="rounded-xl bg-white p-3 shadow-sm ring-1 ring-slate-200"><p className="text-xs text-slate-500">Cluster mendesak</p><p className="text-xl font-bold">{stats.urgent_clusters}</p><p className="text-xs text-slate-500">tier P0/P1 dari {result.clusters.length} cluster</p></div>
          <div className="col-span-2 flex h-3 overflow-hidden rounded-full ring-1 ring-slate-200 sm:col-span-4">
            <div className="bg-red-400" style={{ width: `${((stats.sentiment_distribution.negative ?? 0) / sentimentTotal) * 100}%` }} />
            <div className="bg-slate-300" style={{ width: `${((stats.sentiment_distribution.neutral ?? 0) / sentimentTotal) * 100}%` }} />
            <div className="bg-emerald-400" style={{ width: `${((stats.sentiment_distribution.positive ?? 0) / sentimentTotal) * 100}%` }} />
          </div>
        </section>
      )}

      {result && (
        <section className="mt-6 space-y-3">
          <div className="flex flex-wrap items-center gap-2">
            <p className="text-sm text-slate-500">{result.total_items} item · mode {result.mode} · analisis {result.analysis_id}</p>
            <span className="flex-1" />
            <input value={query} onChange={(e) => setQuery(e.target.value)} placeholder="Cari cluster…" className="rounded-lg border border-slate-300 px-3 py-1.5 text-sm" />
            <select value={tierFilter} onChange={(e) => setTierFilter(e.target.value)} className="rounded-lg border border-slate-300 px-2 py-1.5 text-sm">
              <option value="all">Semua tier</option>
              <option value="P0">P0</option>
              <option value="P1">P1</option>
              <option value="P2">P2</option>
              <option value="P3">P3</option>
            </select>
          </div>
          {visibleClusters.length === 0 && <p className="text-sm text-slate-500">Tidak ada cluster yang cocok dengan filter.</p>}
          {visibleClusters.map((c) => (
            <ClusterCard key={c.id} c={c} items={c.item_ids.map((id) => itemsById.get(id)).filter((x): x is NonNullable<typeof x> => !!x)} />
          ))}
          <div className="flex flex-wrap gap-2 pt-2">
            <button onClick={doExport} className="rounded-lg bg-white px-4 py-2 text-sm font-medium ring-1 ring-slate-300">Export GitHub Issues</button>
            <button onClick={() => downloadExport(result, "csv").catch((e) => setErr(String(e)))} className="rounded-lg bg-white px-4 py-2 text-sm font-medium ring-1 ring-slate-300">Unduh CSV</button>
            <button onClick={() => downloadExport(result, "markdown").catch((e) => setErr(String(e)))} className="rounded-lg bg-white px-4 py-2 text-sm font-medium ring-1 ring-slate-300">Unduh laporan Markdown</button>
          </div>
          {issues && <pre className="overflow-auto rounded-xl bg-slate-900 p-4 text-xs text-slate-100">{issues}</pre>}
        </section>
      )}
    </main>
  );
}
