interface KPI {
  label:     string;
  value:     string;
  change:    string;
  direction: "up" | "down" | "neutral";
}

const COLORS = [
  "#00d4ff",
  "#00e5a0",
  "#f5c842",
  "#ff6b6b",
  "#a78bfa",
];

export default function KPICard({ kpi, index }: { kpi: KPI; index: number }) {
  const color = COLORS[index % COLORS.length];

  const changeColor =
    kpi.direction === "up"   ? "text-[#00e5a0]" :
    kpi.direction === "down" ? "text-[#ff6b6b]" :
                               "text-[#8aa3cc]";

  const arrow =
    kpi.direction === "up"   ? "↑" :
    kpi.direction === "down" ? "↓" : "";

  return (
    <div className="card p-4 relative overflow-hidden transition-all hover:-translate-y-0.5">

      {/* Top color bar */}
      <div
        className="absolute top-0 left-0 right-0 h-[2px] rounded-t-xl"
        style={{ background: color }}
      />

      <div className="text-[11px] text-[#8aa3cc] uppercase tracking-wider font-medium mb-2">
        {kpi.label}
      </div>

      <div className="font-['Syne'] text-[26px] font-bold leading-none mb-1">
        {kpi.value}
      </div>

      <div className={`text-[12px] font-['DM_Mono'] ${changeColor}`}>
        {arrow} {kpi.change}
      </div>

    </div>
  );
}