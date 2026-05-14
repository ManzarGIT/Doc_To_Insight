"use client";
import { useState } from "react";
import { useRouter } from "next/navigation";
import FileUploader from "@/components/FileUploader";
import axios from "axios";

const DEMO_MODE = false; // ← CHANGED

const API = process.env.NEXT_PUBLIC_API_URL;

export default function Home() {
  const [fileIds,   setFileIds]   = useState<number[]>([]);
  const [analyzing, setAnalyzing] = useState(false);
  const router = useRouter();

  const handleFileReady = (file: { id: number }) => {
    setFileIds(prev => [...prev, file.id]);
  };

  const handleAnalyze = async () => {
    if (fileIds.length === 0) return;
    setAnalyzing(true);

    // Start analysis for every uploaded file
    await Promise.all(
      fileIds.map(id => axios.post(`${API}/api/analyze/${id}`))
    );

    // Store the last file id for the dashboard to use
    localStorage.setItem("activeFileId", String(fileIds[fileIds.length - 1]));
    router.push("/dashboard");
  };

  return (
    <div className="max-w-2xl mx-auto">

      {/* Hero */}
      <div className="text-center py-10">
        <h1
          className="font-['Syne'] text-4xl font-bold tracking-tight mb-3"
          style={{
            background: "linear-gradient(135deg, #e8f0fe, #00d4ff)",
            WebkitBackgroundClip: "text",
            WebkitTextFillColor: "transparent",
          }}
        >
          Government Data Intelligence
        </h1>
        <p className="text-[#8aa3cc] text-base leading-relaxed max-w-md mx-auto">
          Upload any government document. Our AI reads it, finds patterns,
          builds dashboards, and answers your questions — automatically.
        </p>
      </div>

      {/* Uploader */}
      <FileUploader
        onFileReady={handleFileReady}
        demoMode={DEMO_MODE}
      />

      {/* Analyze button */}
      {fileIds.length > 0 && (
        <button
          onClick={handleAnalyze}
          disabled={analyzing}
          className="w-full mt-5 py-4 rounded-xl text-[#0a1628]
                     font-['Syne'] font-bold text-base transition-all
                     hover:-translate-y-0.5 disabled:opacity-50
                     disabled:cursor-not-allowed disabled:translate-y-0"
          style={{ background: "linear-gradient(135deg, #0099cc, #00d4ff)" }}
        >
          {analyzing
            ? "Starting AI analysis…"
            : `Analyze ${fileIds.length} file${fileIds.length > 1 ? "s" : ""} with AI →`}
        </button>
      )}

    </div>
  );
}