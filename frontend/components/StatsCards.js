const CARDS = [
  { key: "total", label: "Total processados", accent: "text-slate-900 dark:text-white", ring: "ring-slate-200 dark:ring-slate-800" },
  { key: "respondidos", label: "Respondidos (simples)", accent: "text-green-600 dark:text-green-400", ring: "ring-green-100 dark:ring-slate-800" },
  { key: "aguardando_revisao", label: "Aguardando revisão", accent: "text-amber-600 dark:text-amber-400", ring: "ring-amber-100 dark:ring-slate-800" },
  { key: "ignorados", label: "Ignorados (spam)", accent: "text-slate-400 dark:text-slate-500", ring: "ring-slate-200 dark:ring-slate-800" },
];

export default function StatsCards({ stats }) {
  return (
    <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-4">
      {CARDS.map((c) => (
        <div
          key={c.key}
          className={`rounded-2xl bg-white p-5 shadow-sm ring-1 dark:bg-slate-900 ${c.ring}`}
        >
          <p className="text-sm font-medium text-slate-500 dark:text-slate-400">{c.label}</p>
          <p className={`mt-2 text-3xl font-semibold tabular-nums ${c.accent}`}>
            {stats ? stats[c.key] ?? 0 : "—"}
          </p>
        </div>
      ))}
    </div>
  );
}
