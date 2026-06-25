import { timeAgo } from "@/lib/format";

export default function AgentStatus({ status }) {
  const active = status?.active;

  return (
    <div className="flex flex-wrap items-center gap-x-6 gap-y-2 rounded-2xl bg-white px-5 py-3 shadow-sm ring-1 ring-slate-200 dark:bg-slate-900 dark:ring-slate-800">
      <div className="flex items-center gap-2">
        <span className="relative flex h-2.5 w-2.5">
          {active && (
            <span className="absolute inline-flex h-full w-full animate-ping rounded-full bg-green-400 opacity-75" />
          )}
          <span
            className={`relative inline-flex h-2.5 w-2.5 rounded-full ${
              active ? "bg-green-500" : "bg-slate-300 dark:bg-slate-600"
            }`}
          />
        </span>
        <span className="text-sm font-semibold text-slate-700 dark:text-slate-200">
          {active ? "Agente ativo" : "Agente inativo"}
        </span>
      </div>

      <div className="text-sm text-slate-500 dark:text-slate-400">
        Último processamento:{" "}
        <span className="font-medium text-slate-700 dark:text-slate-200">{timeAgo(status?.last_run)}</span>
      </div>

      <div className="text-sm text-slate-500 dark:text-slate-400">
        Processados hoje:{" "}
        <span className="font-medium text-slate-700 tabular-nums dark:text-slate-200">
          {status?.emails_processed_today ?? "—"}
        </span>
      </div>
    </div>
  );
}
