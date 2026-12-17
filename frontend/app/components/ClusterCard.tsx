import type { Cluster } from "../lib/api";
export default function ClusterCard({ c }: { c: Cluster }) {
  const neg = c.sentiment_breakdown["negative"] ?? 0;
  return (
    <article className="rounded-xl bg-white p-4 shadow-sm ring-1 ring-slate-200">
      <div className="flex items-center justify-between">
        <h3 className="font-semibold capitalize">{c.label}</h3>
        <span className="rounded-full bg-amber-100 px-2 py-0.5 text-xs font-medium text-amber-800">Prioritas {c.priority_score}/100</span>
      </div>
      <p className="mt-1 text-sm text-slate-600">{c.summary}</p>
      <p className="mt-2 text-xs text-slate-500">{c.count} item · {neg} negatif · {c.priority_reason}</p>
      <ul className="mt-2 space-y-1 text-sm text-slate-700">{c.sample_quotes.map((q, i) => <li key={i} className="border-l-2 border-slate-200 pl-2">“{q}”</li>)}</ul>
    </article>
  );
}
