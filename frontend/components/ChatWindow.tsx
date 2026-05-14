"use client";
import { useState, useRef, useEffect } from "react";
import axios from "axios";

const API = process.env.NEXT_PUBLIC_API_URL;

interface Message {
  role:    "user" | "assistant";
  content: string;
}

const SUGGESTED = [
  "Summarize the key findings",
  "What are the top 3 numbers in this document?",
  "Are there any anomalies or risks?",
  "Compare the largest and smallest values",
];

export default function ChatWindow({ fileId }: { fileId: number | null }) {
  const [messages, setMessages] = useState<Message[]>([
    {
      role:    "assistant",
      content: "Hello! I've read your document. Ask me anything about the data — figures, trends, comparisons, or summaries.",
    },
  ]);
  const [input,   setInput]   = useState("");
  const [loading, setLoading] = useState(false);
  const bottomRef             = useRef<HTMLDivElement>(null);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages]);

  const send = async (question?: string) => {
    const q = (question ?? input).trim();
    if (!q || !fileId || loading) return;

    setInput("");
    setMessages(prev => [...prev, { role: "user", content: q }]);
    setLoading(true);

    try {
      const res = await axios.post(`${API}/api/chat/`, {
        file_id:  fileId,
        question: q,
      });
      setMessages(prev => [...prev, { role: "assistant", content: res.data.answer }]);
    } catch {
      setMessages(prev => [...prev, {
        role:    "assistant",
        content: "Something went wrong. Please try again.",
      }]);
    }

    setLoading(false);
  };

  return (
    <div className="card flex flex-col" style={{ height: "calc(100vh - 160px)" }}>

      {/* Messages */}
      <div className="flex-1 overflow-y-auto p-5 flex flex-col gap-4">

        {messages.map((m, i) => (
          <div key={i} className={`flex gap-3 fade-in ${m.role === "user" ? "flex-row-reverse" : ""}`}>

            {/* Avatar */}
            <div className={`w-8 h-8 rounded-full flex items-center justify-center text-[13px] font-bold flex-shrink-0 ${
              m.role === "user"
                ? "bg-[#a78bfa]/20 text-[#a78bfa]"
                : "bg-[#00d4ff]/15 text-[#00d4ff]"
            }`}>
              {m.role === "user" ? "U" : "AI"}
            </div>

            {/* Bubble */}
            <div className={`max-w-[75%] px-4 py-3 text-[14px] leading-relaxed ${
              m.role === "user"
                ? "bg-[#a78bfa]/10 border border-[#a78bfa]/20 rounded-xl rounded-tr-sm"
                : "bg-[#00d4ff]/06 border border-[#00d4ff]/12 rounded-xl rounded-tl-sm"
            }`}>
              {m.content}
            </div>

          </div>
        ))}

        {/* Typing indicator */}
        {loading && (
          <div className="flex gap-3">
            <div className="w-8 h-8 rounded-full bg-[#00d4ff]/15 text-[#00d4ff] flex items-center justify-center text-[13px] font-bold">
              AI
            </div>
            <div className="px-4 py-3 bg-[#00d4ff]/06 border border-[#00d4ff]/12 rounded-xl rounded-tl-sm">
              <span className="inline-flex gap-1 items-center">
                {[0, 1, 2].map(i => (
                  <span
                    key={i}
                    className="w-1.5 h-1.5 rounded-full bg-[#00d4ff]"
                    style={{ animation: "bounce 1.2s infinite", animationDelay: `${i * 0.15}s` }}
                  />
                ))}
              </span>
            </div>
          </div>
        )}

        <div ref={bottomRef} />
      </div>

      {/* Suggested questions — only show at the start */}
      {messages.length <= 1 && (
        <div className="px-5 pb-3 flex flex-wrap gap-2">
          {SUGGESTED.map(q => (
            <button
              key={q}
              onClick={() => send(q)}
              className="text-[12px] px-3 py-1.5 rounded-lg border border-[#00d4ff]/15
                         text-[#8aa3cc] hover:text-[#00d4ff] hover:border-[#00d4ff]/40
                         transition-all bg-transparent"
            >
              {q}
            </button>
          ))}
        </div>
      )}

      {/* Input bar */}
      <div className="p-4 border-t border-[#00d4ff]/10 flex gap-2">
        <input
          value={input}
          onChange={e => setInput(e.target.value)}
          onKeyDown={e => e.key === "Enter" && send()}
          placeholder={fileId ? "Ask anything about your document…" : "Upload and analyze a file first"}
          disabled={!fileId || loading}
          className="flex-1 bg-white/[0.03] border border-[#00d4ff]/12 rounded-xl
                     px-4 py-3 text-[14px] outline-none transition-colors
                     focus:border-[#00d4ff] placeholder-[#4a6080] text-[#e8f0fe]
                     disabled:opacity-40"
        />
        <button
          onClick={() => send()}
          disabled={!fileId || loading || !input.trim()}
          className="w-11 h-11 bg-[#00d4ff] rounded-xl text-[#0a1628] font-bold
                     text-[18px] flex items-center justify-center transition-all
                     hover:bg-[#00b8d9] hover:-translate-y-0.5
                     disabled:opacity-40 disabled:cursor-not-allowed disabled:translate-y-0"
        >
          →
        </button>
      </div>

    </div>
  );
}