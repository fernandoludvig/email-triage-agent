import { useMemo, useState } from "react";
import { CATEGORY_FILTERS, categoryStyle, formatDate } from "@/lib/format";
import UrgencyMeter from "./UrgencyMeter";

export default function EmailTable({ emails }) {
  const [filter, setFilter] = useState("todos");

  const filtered = useMemo(() => {
    if (filter === "todos") return emails;
    return emails.filter((e) => e.categoria === filter);
  }, [emails, filter]);

  return (
    <section className="rounded-2xl bg-white shadow-sm ring-1 ring-slate-200 dark:bg-slate-900 dark:ring-slate-800">
      <div className="flex flex-wrap items-center justify-between gap-3 border-b border-slate-100 px-5 py-4 dark:border-slate-800">
        <h2 className="text-base font-semibold text-slate-800 dark:text-slate-100">E-mails processados</h2>
        <div className="flex flex-wrap gap-1.5">
          {CATEGORY_FILTERS.map((f) => (
            <button
              key={f}
              onClick={() => setFilter(f)}
              className={`rounded-full px-3 py-1 text-xs font-medium capitalize transition ${
                filter === f
                  ? "bg-slate-900 text-white dark:bg-white dark:text-slate-900"
                  : "bg-slate-100 text-slate-600 hover:bg-slate-200 dark:bg-slate-800 dark:text-slate-300 dark:hover:bg-slate-700"
              }`}
            >
              {f}
            </button>
          ))}
        </div>
      </div>

      <div className="overflow-x-auto">
        <table className="w-full text-left text-sm">
          <thead className="text-xs uppercase tracking-wide text-slate-400 dark:text-slate-500">
            <tr className="border-b border-slate-100 dark:border-slate-800">
              <th className="px-5 py-3 font-medium">Remetente</th>
              <th className="px-5 py-3 font-medium">Assunto</th>
              <th className="px-5 py-3 font-medium">Categoria</th>
              <th className="px-5 py-3 font-medium">Urgência</th>
              <th className="px-5 py-3 font-medium">Resumo</th>
              <th className="px-5 py-3 font-medium whitespace-nowrap">Data</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-50 dark:divide-slate-800/70">
            {filtered.length === 0 && (
              <tr>
                <td colSpan={6} className="px-5 py-10 text-center text-slate-400">
                  Nenhum e-mail nesta categoria.
                </td>
              </tr>
            )}
            {filtered.map((e) => {
              const cat = categoryStyle(e.categoria);
              return (
                <tr key={e.id} className="align-top hover:bg-slate-50/60 dark:hover:bg-slate-800/40">
                  <td className="px-5 py-3 text-slate-700 dark:text-slate-300">
                    <div className="max-w-[180px] truncate" title={e.remetente}>
                      {e.remetente}
                    </div>
                  </td>
                  <td className="px-5 py-3 font-medium text-slate-800 dark:text-slate-100">
                    <div className="max-w-[220px] truncate" title={e.assunto}>
                      {e.assunto || "—"}
                    </div>
                  </td>
                  <td className="px-5 py-3">
                    <span className={`inline-flex rounded-full px-2.5 py-0.5 text-xs font-medium ${cat.badge}`}>
                      {cat.label}
                    </span>
                  </td>
                  <td className="px-5 py-3">
                    <UrgencyMeter value={e.urgencia} />
                  </td>
                  <td className="px-5 py-3 text-slate-500 dark:text-slate-400">
                    <div className="max-w-[320px] truncate" title={e.resumo}>
                      {e.resumo || "—"}
                    </div>
                  </td>
                  <td className="px-5 py-3 whitespace-nowrap text-slate-400 dark:text-slate-500">
                    {formatDate(e.created_at)}
                  </td>
                </tr>
              );
            })}
          </tbody>
        </table>
      </div>
    </section>
  );
}
