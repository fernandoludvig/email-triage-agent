export default function UrgencyMeter({ value }) {
  const v = Number(value) || 0;
  const color =
    v >= 5 ? "bg-red-500" : v >= 4 ? "bg-orange-500" : v >= 3 ? "bg-amber-400" : "bg-slate-300";

  return (
    <div className="flex items-center gap-1.5">
      <div className="flex gap-0.5">
        {[1, 2, 3, 4, 5].map((i) => (
          <span
            key={i}
            className={`h-3 w-1.5 rounded-sm ${i <= v ? color : "bg-slate-200 dark:bg-slate-700"}`}
          />
        ))}
      </div>
      <span className="text-xs font-medium tabular-nums text-slate-500 dark:text-slate-400">{v}/5</span>
    </div>
  );
}
