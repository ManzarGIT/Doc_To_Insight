"use client";
import Link from "next/link";
import { usePathname } from "next/navigation";

const links = [
  { href: "/",          label: "Upload"    },
  { href: "/dashboard", label: "Dashboard" },
  { href: "/chat",      label: "AI Chat"   },
];

export default function Nav() {
  const path = usePathname();

  return (
    <nav className="sticky top-0 z-50 flex items-center justify-between px-6 py-4
                    bg-[#0a1628]/95 backdrop-blur-sm
                    border-b border-[#00d4ff]/10">

      {/* Brand */}
      <div className="flex items-center gap-2 font-['Syne'] text-base font-bold tracking-tight">
        <span className="w-2 h-2 rounded-full bg-[#00d4ff] animate-pulse" />
        GovIntel
      </div>

      {/* Nav tabs */}
      <div className="flex gap-1 bg-white/[0.03] p-1 rounded-xl border border-[#00d4ff]/10">
        {links.map(l => (
          <Link
            key={l.href}
            href={l.href}
            className={`px-4 py-1.5 rounded-lg text-sm font-medium transition-all ${
              path === l.href
                ? "bg-[#162a52] text-[#00d4ff] border border-[#00d4ff]/30"
                : "text-[#8aa3cc] hover:text-white hover:bg-white/[0.04]"
            }`}
          >
            {l.label}
          </Link>
        ))}
      </div>

      {/* Status indicator */}
      <div className="flex items-center gap-2 text-xs text-[#00e5a0] font-['DM_Mono']">
        <span className="w-1.5 h-1.5 rounded-full bg-[#00e5a0] animate-pulse" />
        AI Engine Online
      </div>

    </nav>
  );
}