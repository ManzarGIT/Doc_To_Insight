"use client";
import {
  BarChart, Bar,
  LineChart, Line,
  PieChart, Pie, Cell,
  XAxis, YAxis, Tooltip, Legend,
  ResponsiveContainer,
} from "recharts";

interface Dataset {
  label: string;
  data:  number[];
  color?: string;
}

interface ChartConfig {
  type:     "bar" | "line" | "pie" | "doughnut";
  title:    string;
  subtitle: string;
  labels:   string[];
  datasets: Dataset[];
}

const COLORS = ["#00d4ff", "#00e5a0", "#f5c842", "#ff6b6b", "#a78bfa", "#0099cc"];

const TOOLTIP_STYLE = {
  backgroundColor: "#0f1f3d",
  border:          "0.5px solid rgba(0,212,255,0.2)",
  borderRadius:    "8px",
  color:           "#e8f0fe",
  fontSize:        "12px",
};

export default function ChartPanel({ chart }: { chart: ChartConfig }) {

  // Build a flat array recharts can use: [{ label, Series1, Series2 }, ...]
  const flatData = chart.labels.map((label, i) => {
    const point: Record<string, string | number> = { label };
    chart.datasets.forEach(ds => {
      point[ds.label] = ds.data[i] ?? 0;
    });
    return point;
  });

  // Pie data is a different shape
  const pieData = chart.labels.map((label, i) => ({
    name:  label,
    value: chart.datasets[0]?.data[i] ?? 0,
  }));

  const axisStyle = { fill: "#4a6080", fontSize: 11 };
  const gridColor = "rgba(255,255,255,0.05)";

  return (
    <div className="card p-5">

      {/* Header */}
      <div className="font-['Syne'] font-semibold text-[14px] text-[#e8f0fe] mb-0.5">
        {chart.title}
      </div>
      <div className="text-[12px] text-[#4a6080] mb-4">
        {chart.subtitle}
      </div>

      <ResponsiveContainer width="100%" height={220}>

        {/* BAR CHART */}
        {chart.type === "bar" ? (
          <BarChart data={flatData} barCategoryGap="30%">
            <XAxis dataKey="label" tick={axisStyle} axisLine={false} tickLine={false} />
            <YAxis tick={axisStyle} axisLine={false} tickLine={false} />
            <Tooltip contentStyle={TOOLTIP_STYLE} cursor={{ fill: "rgba(0,212,255,0.04)" }} />
            {chart.datasets.length > 1 && <Legend wrapperStyle={{ fontSize: 12, color: "#8aa3cc" }} />}
            {chart.datasets.map((ds, i) => (
              <Bar
                key={ds.label}
                dataKey={ds.label}
                fill={ds.color ?? COLORS[i % COLORS.length]}
                radius={[4, 4, 0, 0]}
              />
            ))}
          </BarChart>

        /* LINE CHART */
        ) : chart.type === "line" ? (
          <LineChart data={flatData}>
            <XAxis dataKey="label" tick={axisStyle} axisLine={false} tickLine={false} />
            <YAxis tick={axisStyle} axisLine={false} tickLine={false} />
            <Tooltip contentStyle={TOOLTIP_STYLE} />
            {chart.datasets.length > 1 && <Legend wrapperStyle={{ fontSize: 12, color: "#8aa3cc" }} />}
            {chart.datasets.map((ds, i) => (
              <Line
                key={ds.label}
                type="monotone"
                dataKey={ds.label}
                stroke={ds.color ?? COLORS[i % COLORS.length]}
                strokeWidth={2}
                dot={false}
                activeDot={{ r: 4 }}
              />
            ))}
          </LineChart>

        /* PIE / DOUGHNUT CHART */
        ) : (
          <PieChart>
            <Pie
              data={pieData}
              cx="50%"
              cy="50%"
              innerRadius={chart.type === "doughnut" ? 55 : 0}
              outerRadius={85}
              paddingAngle={2}
              dataKey="value"
            >
              {pieData.map((_, i) => (
                <Cell key={i} fill={COLORS[i % COLORS.length]} />
              ))}
            </Pie>
            <Tooltip contentStyle={TOOLTIP_STYLE} />
            <Legend wrapperStyle={{ fontSize: 12, color: "#8aa3cc" }} />
          </PieChart>
        )}

      </ResponsiveContainer>
    </div>
  );
}