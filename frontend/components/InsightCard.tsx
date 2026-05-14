interface Insight {
  title: string;
  body:  string;
  type:  "positive" | "warning" | "negative" | "neutral";
}

const config = {
  positive: {
    icon:       "✅",
    iconBg:     "bg-[#00e5a0]/10",
    borderLeft: "border-l-[#00e5a0]",
  },
  warning: {
    icon:       "⚠️",
    iconBg:     "bg-[#f5c842]/10",
    borderLeft: "border-l-[#f5c842]",
  },
  negative: {
    icon:       "❌",
    iconBg:     "bg-[#ff6b6b]/10",
    borderLeft: "border-l-[#ff6b6b]",
  },
  neutral: {
    icon:       "💡",
    iconBg:     "bg-[#00d4ff]/10",
    borderLeft: "border-l-[#00d4ff]",
  },
};

export default function InsightCard({ insight }: { insight: Insight }) {
  const style = config[insight.type] ?? config.neutral;

  return (
    <div className={`card p-4 flex gap-3 border-l-2 ${style.borderLeft} transition-all hover:-translate-y-0.5`}>

      {/* Icon */}
      <div className={`w-9 h-9 rounded-lg flex items-center justify-center text-lg flex-shrink-0 ${style.iconBg}`}>
        {style.icon}
      </div>

      {/* Text */}
      <div>
        <div className="font-['Syne'] font-semibold text-[13px] text-[#e8f0fe] mb-1">
          {insight.title}
        </div>
        <div className="text-[12px] text-[#8aa3cc] leading-relaxed">
          {insight.body}
        </div>
      </div>

    </div>
  );
}