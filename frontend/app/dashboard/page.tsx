"use client";
import { useEffect, useState } from "react";
import axios from "axios";
import KPICard     from "@/components/KPICard";
import InsightCard from "@/components/InsightCard";
import ChartPanel  from "@/components/ChartPanel";

const API = process.env.NEXT_PUBLIC_API_URL;

export default function DashboardPage() {
  const [data,   setData]   = useState<any>(null);
  const [status, setStatus] = useState<"loading" | "ready" | "no-file" | "timeout">("loading");

  useEffect(() => {
    const id = localStorage.getItem("activeFileId");
    if (!id) { setStatus("no-file"); return; }
    pollForResults(id);
  }, []);

  const pollForResults = async (id: string) => {
    for (let i = 0; i < 30; i++) {
      try {
        const res = await axios.get(`${API}/api/analyze/${id}`);
        if (res.data.ready) {
          setData(res.data);
          setStatus("ready");
          return;
        }
      } catch {
        // keep polling
      }
      await new Promise(r => setTimeout(r, 2000));
    }
    setStatus("timeout");
  };

  // ── Loading states ──────────────────────────────────────────────────────
  if (status === "no-file") return (
    <div className="text-center mt-24">
      <div className="text-4xl mb-4">📂</div>
      <div className="text-[#8aa3cc] text-lg mb-2">No file analyzed yet.</div>
      <a href="/" className="text-[#00d4ff] underline text-sm">
        Go to Upload
      </a>
    </div>
  );

  if (status === "loading") return (
    <div className="text-center mt-24">
      <div className="text-4xl mb-4 animate-bounce">🤖</div>
      <div className="text-[#8aa3cc] text-lg animate-pulse mb-2">
        AI is reading and analyzing your document…
      </div>
      <div className="text-[#4a6080] text-sm">
        This usually takes 20–40 seconds
      </div>

      {/* Progress bar animation */}
      <div className="mt-6 max-w-xs mx-auto h-1 bg-white/5 rounded-full overflow-hidden">
        <div
          className="h-full bg-[#00d4ff] rounded-full"
          style={{ animation: "progressBar 2s ease-in-out infinite" }}
        />
      </div>

      <style>{`
        @keyframes progressBar {
          0%   { width: 0%;   margin-left: 0; }
          50%  { width: 70%;  margin-left: 15%; }
          100% { width: 0%;   margin-left: 100%; }
        }
      `}</style>
    </div>
  );

  if (status === "timeout") return (
    <div className="text-center mt-24">
      <div className="text-4xl mb-4">⏱️</div>
      <div className="text-[#ff6b6b] text-lg mb-2">Analysis timed out.</div>
      <a href="/" className="text-[#00d4ff] underline text-sm">
        Try uploading again
      </a>
    </div>
  );

  if (!data) return null;

  // ── Dashboard ───────────────────────────────────────────────────────────
  return (
    <div>

      {/* Header */}
      <div className="flex items-center justify-between mb-6">
        <div>
          <h1 className="font-['Syne'] text-2xl font-bold tracking-tight">
            Analysis Dashboard
          </h1>
          <p className="text-sm text-[#8aa3cc] mt-1">
            AI-generated insights from your uploaded document
          </p>
        </div>
        <a href="/" className="btn-ghost text-sm">
          ← Upload another file
        </a>
      </div>

      {/* AI Summary */}
      {data.summary && (
        <div className="card p-5 mb-6">
          <div className="text-[11px] text-[#8aa3cc] uppercase tracking-widest
                          font-medium mb-3">
            AI Summary
          </div>
          <p className="text-sm leading-relaxed text-[#c8d8f0]">
            {data.summary}
          </p>
        </div>
      )}

      {/* KPI Cards */}
      {data.kpis?.length > 0 && (
        <div className="grid grid-cols-2 md:grid-cols-4 gap-3 mb-6">
          {data.kpis.map((kpi: any, i: number) => (
            <KPICard key={i} kpi={kpi} index={i} />
          ))}
        </div>
      )}

      {/* Charts */}
      {data.charts?.length > 0 && (
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4 mb-6">
          {data.charts.map((chart: any, i: number) => (
            <ChartPanel key={i} chart={chart} />
          ))}
        </div>
      )}

      {/* Insights */}
      {data.insights?.length > 0 && (
        <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
          {data.insights.map((ins: any, i: number) => (
            <InsightCard key={i} insight={ins} />
          ))}
        </div>
      )}

    </div>
  );
}