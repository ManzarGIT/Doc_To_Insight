"use client";
import { useState, useRef } from "react";
import axios from "axios";

const API = process.env.NEXT_PUBLIC_API_URL;

interface UploadedFile {
  id:        number;
  filename:  string;
  file_type: string;
  file_size: number;
  status:    string;
}

interface Props {
  onFileReady: (file: UploadedFile) => void;
  demoMode?:   boolean;
}

const TYPE_BADGE: Record<string, string> = {
  pdf:  "bg-red-500/15 text-red-400",
  xlsx: "bg-emerald-500/15 text-emerald-400",
  xls:  "bg-emerald-500/15 text-emerald-400",
  csv:  "bg-purple-500/15 text-purple-400",
  json: "bg-yellow-500/15 text-yellow-400",
  docx: "bg-blue-500/15 text-blue-400",
};

function formatSize(bytes: number): string {
  if (bytes >= 1_000_000) return `${(bytes / 1_000_000).toFixed(1)} MB`;
  return `${(bytes / 1000).toFixed(0)} KB`;
}

export default function FileUploader({ onFileReady, demoMode = false }: Props) {
  const [files,     setFiles]     = useState<UploadedFile[]>([]);
  const [uploading, setUploading] = useState(false);
  const [dragOver,  setDragOver]  = useState(false);
  const inputRef = useRef<HTMLInputElement>(null);

  // ── Upload a real file to backend ───────────────────────────────────────
  const uploadFile = async (file: File) => {
    const ext = file.name.split(".").pop()?.toLowerCase() ?? "";
    const allowed = ["pdf", "xlsx", "xls", "csv", "json", "docx"];

    if (!allowed.includes(ext)) {
      alert(`File type .${ext} is not supported.\nAllowed: PDF, Excel, CSV, JSON, Word`);
      return;
    }

    const form = new FormData();
    form.append("file", file);

    // Show file immediately as "uploading"
    const tempFile: UploadedFile = {
      id:        Date.now(),
      filename:  file.name,
      file_type: ext,
      file_size: file.size,
      status:    "uploading",
    };
    setFiles(prev => [...prev, tempFile]);

    try {
      const res = await axios.post(`${API}/api/upload/`, form, {
        headers: { "Content-Type": "multipart/form-data" },
      });

      // Replace temp entry with real one from backend
      setFiles(prev =>
        prev.map(f => f.id === tempFile.id ? { ...res.data, status: "ready" } : f)
      );
      onFileReady(res.data);

    } catch (err) {
      console.error("Upload error:", err);
      setFiles(prev => prev.filter(f => f.id !== tempFile.id));
      alert(`Upload failed for ${file.name}.\nMake sure the backend is running on port 8000.`);
    }
  };

  // ── Handle files selected via input or drop ─────────────────────────────
  const handleFiles = async (selectedFiles: FileList | null) => {
    if (!selectedFiles || selectedFiles.length === 0) return;
    setUploading(true);
    for (let i = 0; i < selectedFiles.length; i++) {
      await uploadFile(selectedFiles[i]);
    }
    setUploading(false);
  };

  // ── Drag and drop handlers ──────────────────────────────────────────────
  const onDragOver  = (e: React.DragEvent) => { e.preventDefault(); setDragOver(true);  };
  const onDragLeave = (e: React.DragEvent) => { e.preventDefault(); setDragOver(false); };
  const onDrop      = (e: React.DragEvent) => {
    e.preventDefault();
    setDragOver(false);
    handleFiles(e.dataTransfer.files);
  };

  return (
    <div>

      {/* Hidden real file input */}
      <input
        ref={inputRef}
        type="file"
        multiple
        accept=".pdf,.xlsx,.xls,.csv,.json,.docx"
        style={{ display: "none" }}
        onChange={e => handleFiles(e.target.files)}
      />

      {/* Drop zone */}
      <div
        onDragOver={onDragOver}
        onDragLeave={onDragLeave}
        onDrop={onDrop}
        onClick={() => inputRef.current?.click()}
        className={`card p-12 text-center cursor-pointer transition-all select-none
          ${dragOver
            ? "border-[#00d4ff] bg-[#00d4ff]/06"
            : "hover:border-[#00d4ff]/40"
          }`}
      >
        <div className="text-5xl mb-4 opacity-60">
          {dragOver ? "📥" : "📂"}
        </div>

        <h3 className="font-['Syne'] text-lg font-semibold mb-2">
          {dragOver
            ? "Drop your file here!"
            : "Drag files here or click to browse"}
        </h3>

        <p className="text-sm text-[#8aa3cc] mb-5">
          PDF, Excel, CSV, JSON, Word — all supported
        </p>

        <button
          className="btn-primary"
          disabled={uploading}
          onClick={e => { e.stopPropagation(); inputRef.current?.click(); }}
        >
          {uploading ? "Uploading…" : "Choose Files"}
        </button>

      </div>

      {/* File list */}
      {files.length > 0 && (
        <div className="card mt-4 overflow-hidden">

          <div className="px-5 py-3 border-b border-[#00d4ff]/10
                          text-sm text-[#8aa3cc] font-['Syne']
                          flex justify-between items-center">
            <span>Uploaded Files</span>
            <span className="text-[#00d4ff] font-['DM_Mono']">
              {files.length} file{files.length > 1 ? "s" : ""}
            </span>
          </div>

          {files.map((f, i) => (
            <div
              key={i}
              className="flex items-center gap-3 px-5 py-3
                         border-b border-[#00d4ff]/08 last:border-0
                         text-sm hover:bg-[#00d4ff]/03 transition-colors"
            >
              {/* Badge */}
              <span className={`px-2 py-0.5 rounded text-xs
                                font-['DM_Mono'] font-medium
                                ${TYPE_BADGE[f.file_type] ?? "bg-white/10 text-white"}`}>
                .{f.file_type.toUpperCase()}
              </span>

              {/* Name */}
              <span className="flex-1 truncate text-[#e8f0fe]">
                {f.filename}
              </span>

              {/* Size */}
              <span className="text-[#4a6080] text-xs">
                {formatSize(f.file_size)}
              </span>

              {/* Status */}
              {f.status === "uploading" ? (
                <span className="text-[#f5c842] text-xs font-['DM_Mono']
                                 flex items-center gap-1">
                  <span className="w-1.5 h-1.5 rounded-full bg-[#f5c842]
                                   animate-pulse" />
                  Uploading…
                </span>
              ) : (
                <span className="text-[#00e5a0] text-xs font-['DM_Mono']
                                 flex items-center gap-1">
                  <span className="w-1.5 h-1.5 rounded-full bg-[#00e5a0]" />
                  Ready
                </span>
              )}
            </div>
          ))}

        </div>
      )}

    </div>
  );
}