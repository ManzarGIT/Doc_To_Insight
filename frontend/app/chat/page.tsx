"use client";
import { useEffect, useState } from "react";
import ChatWindow from "@/components/ChatWindow";

export default function ChatPage() {
  const [fileId, setFileId] = useState<number | null>(null);

  useEffect(() => {
    const stored = localStorage.getItem("activeFileId");
    if (stored) setFileId(Number(stored));
  }, []);

  return (
    <div className="max-w-3xl mx-auto">
      <div className="mb-4">
        <h1 className="font-['Syne'] text-2xl font-bold tracking-tight">
          AI Document Chat
        </h1>
        <p className="text-sm text-[#8aa3cc] mt-1">
          Ask anything about your uploaded document
        </p>
      </div>

      {!fileId && (
        <div className="text-center mt-16">
          <div className="text-4xl mb-4">💬</div>
          <div className="text-[#8aa3cc] mb-2">No document loaded yet.</div>
          <a href="/" className="text-[#00d4ff] underline text-sm">
            Upload and analyze a file first
          </a>
        </div>
      )}

      {fileId && <ChatWindow fileId={fileId} />}
    </div>
  );
}