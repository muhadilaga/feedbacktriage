"use client";
import { useState } from "react";
import { analyzeText, exportIssues, type TriageResult } from "./lib/api";
import ClusterCard from "./components/ClusterCard";

const SAMPLE = `Aplikasi lambat banget saat loading, tolong diperbaiki
Login sering error, gagal masuk terus
Fitur export-nya bagus, cepat dan mudah
Harga langganan terasa mahal untuk tim kecil
Tolong tambah fitur dark mode
Crash lagi saat upload file besar`;

export default function Page() {
  const [text, setText] = useState(SAMPLE);
  const [result, setResult] = useState<TriageResult | null>(null);
  const [issues, setIssues] = useState<string>("");
  const [busy, setBusy] = useState(false);
  const [err, setErr] = useState("");
  async function run() {
    setBusy(true); setErr("");
    try { setResult(await analyzeText(text)); } catch (e) { setErr(e instanceof Error ? e.message : "Gagal"); } finally { setBusy(false); }
  }
  async function doExport() {
    if (!result) return;
    const data = await exportIssues(result);
    setIssues(JSON.stringify(data.issues, null, 2));
  }
  return (
    <main className="mx-auto max-w-3xl p-6">
      <h1 className="text-3xl font-bold">FeedbackTriage</h1>
      <p className="mt-1 text-slate-600">Tempel feedback pengguna — dikelompokkan per tema, dibaca sentimennya, diberi skor prioritas. Mode Fireworks aktif bila API key terpasang; tanpa key berjalan local-fallback.</p>
      <section className="mt-6 rounded-xl bg-white p-4 shadow-sm ring-1 ring-slate-200">
        <label className="text-sm font-medium">Feedback (satu per baris)</label>
        <textarea className="mt-2 h-40 w-full rounded-lg border border-slate-300 p-3 text-sm" value={text} onChange={(e) => setText(e.target.value)} />
        <div className="mt-3 flex gap-2">
          <button onClick={run} disabled={busy} className="rounded-lg bg-slate-900 px-4 py-2 text-sm font-medium text-white disabled:opacity-50">{busy ? "Menganalisis…" : "Analyze"}</button>
          {result && <button onClick={doExport} className="rounded-lg bg-white px-4 py-2 text-sm font-medium ring-1 ring-slate-300">Export GitHub Issues</button>}
        </div>
        {err && <p className="mt-2 text-sm text-red-600">{err} — pastikan backend jalan di port 8000.</p>}
      </section>
      {result && (
        <section className="mt-6 space-y-3">
          <p className="text-sm text-slate-500">{result.total_items} item · mode {result.mode} · analisis {result.analysis_id}</p>
          {result.clusters.map((c) => <ClusterCard key={c.id} c={c} />)}
          {issues && <pre className="overflow-auto rounded-xl bg-slate-900 p-4 text-xs text-slate-100">{issues}</pre>}
        </section>
      )}
    </main>
  );
}
