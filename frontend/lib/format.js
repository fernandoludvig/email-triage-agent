// Helpers de formatação e estilos compartilhados.

export const CATEGORY_STYLES = {
  simples: {
    label: "Simples",
    badge:
      "bg-green-100 text-green-700 ring-1 ring-green-600/20 dark:bg-green-500/15 dark:text-green-300 dark:ring-green-400/20",
  },
  urgente: {
    label: "Urgente",
    badge:
      "bg-red-100 text-red-700 ring-1 ring-red-600/20 dark:bg-red-500/15 dark:text-red-300 dark:ring-red-400/20",
  },
  complexo: {
    label: "Complexo",
    badge:
      "bg-amber-100 text-amber-700 ring-1 ring-amber-600/20 dark:bg-amber-500/15 dark:text-amber-300 dark:ring-amber-400/20",
  },
  ignorar: {
    label: "Ignorar",
    badge:
      "bg-slate-100 text-slate-600 ring-1 ring-slate-500/20 dark:bg-slate-700/50 dark:text-slate-300 dark:ring-slate-500/30",
  },
};

export const CATEGORY_FILTERS = ["todos", "simples", "urgente", "complexo", "ignorar"];

export function categoryStyle(categoria) {
  return (
    CATEGORY_STYLES[categoria] || {
      label: categoria || "—",
      badge:
        "bg-slate-100 text-slate-600 ring-1 ring-slate-500/20 dark:bg-slate-700/50 dark:text-slate-300 dark:ring-slate-500/30",
    }
  );
}

export function formatDate(iso) {
  if (!iso) return "—";
  const d = new Date(iso);
  if (Number.isNaN(d.getTime())) return "—";
  return d.toLocaleString("pt-BR", {
    day: "2-digit",
    month: "2-digit",
    hour: "2-digit",
    minute: "2-digit",
  });
}

export function timeAgo(iso) {
  if (!iso) return "nunca";
  const diff = Date.now() - new Date(iso).getTime();
  if (Number.isNaN(diff)) return "—";
  const min = Math.floor(diff / 60000);
  if (min < 1) return "agora mesmo";
  if (min < 60) return `há ${min} min`;
  const h = Math.floor(min / 60);
  if (h < 24) return `há ${h}h`;
  return `há ${Math.floor(h / 24)}d`;
}
