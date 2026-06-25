import { useState } from "react";
import { categoryStyle, formatDate } from "@/lib/format";
import UrgencyMeter from "./UrgencyMeter";

export default function ReviewQueue({ items, onResolve }) {
  const [busyId, setBusyId] = useState(null);

  async function handleResolve(id) {
    setBusyId(id);
    try {
      await onResolve(id);
    } finally {
      setBusyId(null);
    }
  }

  return (
    <section className="rounded-2xl bg-white shadow-sm ring-1 ring-slate-200 dark:bg-slate-900 dark:ring-slate-800">
      <div className="flex items-center justify-between border-b border-slate-100 px-5 py-4 dark:border-slate-800">
        <h2 className="text-base font-semibold text-slate-800 dark:text-slate-100">Fila de revisão</h2>
        <span className="rounded-full bg-amber-100 px-2.5 py-0.5 text-xs font-semibold text-amber-700 dark:bg-amber-500/15 dark:text-amber-300">
          {items.length} pendente{items.length === 1 ? "" : "s"}
        </span>
      </div>

      {items.length === 0 ? (
        <div className="px-5 py-10 text-center text-slate-400">
          🎉 Nenhum e-mail aguardando revisão.
        </div>
      ) : (
        <ul className="divide-y divide-slate-100 dark:divide-slate-800">
          {items.map((e) => {
            const cat = categoryStyle(e.categoria);
            return (
              <li key={e.id} className="px-5 py-4">
                <div className="flex flex-wrap items-start justify-between gap-3">
                  <div className="min-w-0 flex-1">
                    <div className="flex items-center gap-2">
                      <span className={`inline-flex rounded-full px-2.5 py-0.5 text-xs font-medium ${cat.badge}`}>
                        {cat.label}
                      </span>
                      <UrgencyMeter value={e.urgencia} />
                      <span className="text-xs text-slate-400 dark:text-slate-500">{formatDate(e.created_at)}</span>
                    </div>
                    <p className="mt-2 truncate font-medium text-slate-800 dark:text-slate-100" title={e.assunto}>
                      {e.assunto || "—"}
                    </p>
                    <p className="truncate text-sm text-slate-500 dark:text-slate-400" title={e.remetente}>
                      {e.remetente}
                    </p>
                    <p className="mt-1 text-sm text-slate-600 dark:text-slate-300">{e.resumo}</p>

                    {e.resposta_sugerida && (
                      <div className="mt-2 rounded-lg bg-slate-50 p-3 text-sm text-slate-600 ring-1 ring-slate-100 dark:bg-slate-800/60 dark:text-slate-300 dark:ring-slate-700">
                        <span className="mb-1 block text-xs font-semibold uppercase tracking-wide text-slate-400 dark:text-slate-500">
                          Resposta sugerida
                        </span>
                        {e.resposta_sugerida}
                      </div>
                    )}
                  </div>

                  <button
                    onClick={() => handleResolve(e.id)}
                    disabled={busyId === e.id}
                    className="shrink-0 rounded-lg bg-emerald-600 px-3 py-2 text-sm font-medium text-white transition hover:bg-emerald-500 disabled:opacity-50"
                  >
                    {busyId === e.id ? "Salvando…" : "Marcar como resolvido"}
                  </button>
                </div>
              </li>
            );
          })}
        </ul>
      )}
    </section>
  );
}
