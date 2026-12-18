"use client";
import { useState } from "react";
import type { Cluster, FeedbackItem } from "../lib/api";

const TIER_STYLE: Record<string, string> = {
  P0: "bg-red-100 text-red-800",
  P1: "bg-amber-100 text-amber-800",
  P2: "bg-sky-100 text-sky-800",
  P3: "bg-slate-100 text-slate-600",
};
const SENT_STYLE: Record<string, string> = {
  negative: "bg-red-50 text-red-700",
  positive: "bg-emerald-50 text-emerald-700",
  neutral: "bg-slate-50 text-slate-600",
};

export default function ClusterCard({ c, items }: { c: Cluster; items: FeedbackItem[] }) {
  const [open, setOpen] = useState(false);
  const total = Math.max(c.count, 1);
  return (
    <article className="rounded-xl bg-white p-4 shadow-sm ring-1 ring-slate-200">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <h3 className="font-semibold capitalize">{c.label}</h3>
        <span className={`rounded-full px-2 py-0.5 text-xs font-semibold ${TIER_STYLE[c.priority_tier] ?? TIER_STYLE.P3}`}>
          {c.priority_tier} · Prioritas {c.priority_score}/100
        </span>
      </div>
      <div className="mt-2 h-1.5 w-full overflow-hidden rounded bg-slate-100">
        <div className="h-full bg-amber-400" style={{ width: `${Math.min(100, c.priority_score)}%` }} />
      </div>
      <p className="mt-2 text-sm text-slate-700">{c.summary}</p>
      <div className="mt-2 flex flex-wrap gap-1">
        {c.keywords.map((k) => (
          <span key={k} className="rounded bg-slate-100 px-1.5 py-0.5 text-xs text-slate-600">{k}</span>
        ))}
      </div>
      <div className="mt-2 flex flex-wrap gap-1 text-xs">
        {Object.entries(c.sentiment_breakdown).map(([s, n]) => (
          <span key={s} className={`rounded px-1.5 py-0.5 ${SENT_STYLE[s] ?? SENT_STYLE.neutral}`}>{s}: {n} ({Math.round((n / total) * 100)}%)</span>
        ))}
      </div>
      <p className="mt-2 text-xs text-slate-500">{c.count} item · {c.priority_reason}</p>
      <p className="mt-1 text-sm text-slate-800"><span className="font-medium">Aksi saran:</span> {c.suggested_action}</p>
      <ul className="mt-2 space-y-1 text-sm text-slate-700">
        {c.sample_quotes.map((q, i) => (
          <li key={i} className="border-l-2 border-slate-200 pl-2">“{q}”</li>
        ))}
      </ul>
      <button onClick={() => setOpen(!open)} className="mt-3 text-xs font-medium text-sky-700 hover:underline">
        {open ? "Sembunyikan semua item" : `Lihat semua ${items.length} item`}
      </button>
      {open && (
        <ul className="mt-2 space-y-1 text-sm text-slate-600">
          {items.map((it) => (
            <li key={it.id} className="flex items-start justify-between gap-2 border-t border-slate-100 pt-1">
              <span>{it.text}{it.duplicate_count > 1 && <span className="ml-1 text-xs text-slate-400">×{it.duplicate_count}</span>}</span>
              <span className={`shrink-0 rounded px-1.5 py-0.5 text-xs ${SENT_STYLE[it.sentiment ?? "neutral"] ?? SENT_STYLE.neutral}`}>{it.sentiment ?? "neutral"}</span>
            </li>
          ))}
        </ul>
      )}
    </article>
  );
}
