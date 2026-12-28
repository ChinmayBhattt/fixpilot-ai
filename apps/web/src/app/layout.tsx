import type { Metadata } from "next";
import Link from "next/link";
import { Activity, Bug, CheckSquare, Plug, ShieldCheck, Terminal } from "lucide-react";
import "./globals.css";

export const metadata: Metadata = {
  title: "FixPilot AI — Autonomous Bug Resolution Platform",
  description: "AI-Powered Autonomous Bug Resolution & Deployment Control Plane",
};

const NAV = [
  { href: "/", label: "Overview", icon: Activity },
  { href: "/approvals", label: "Approval Center", icon: CheckSquare },
  { href: "/integrations", label: "Integrations", icon: Plug },
];

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en" className="dark">
      <body className="min-h-screen flex bg-[#09090b] text-zinc-100 antialiased">
        <aside className="w-60 shrink-0 border-r border-zinc-800 bg-[#0c0c0f] flex flex-col">
          <div className="h-14 px-5 flex items-center gap-2.5 border-b border-zinc-800">
            <div className="w-7 h-7 rounded-md bg-zinc-100 text-zinc-950 flex items-center justify-center">
              <Terminal className="w-4 h-4" />
            </div>
            <div>
              <p className="text-sm font-semibold tracking-tight leading-none">FixPilot AI</p>
              <p className="text-[10px] text-zinc-500 mt-0.5 uppercase tracking-wider">Free-First Mode</p>
            </div>
          </div>
          <nav className="p-3 space-y-1 flex-1">
            {NAV.map((item) => {
              const Icon = item.icon;
              return (
                <Link
                  key={item.href}
                  href={item.href}
                  className="flex items-center gap-2.5 px-3 py-2 rounded-md text-sm text-zinc-300 hover:bg-zinc-800/70 hover:text-white transition-colors"
                >
                  <Icon className="w-4 h-4 text-zinc-400" />
                  {item.label}
                </Link>
              );
            })}
          </nav>
          <div className="p-4 border-t border-zinc-800 text-xs text-zinc-500 flex items-center gap-2">
            <ShieldCheck className="w-4 h-4 text-emerald-500 shrink-0" />
            <span>Single-use POST approval enforced</span>
          </div>
        </aside>
        <main className="flex-1 min-w-0 overflow-y-auto">
          <div className="max-w-6xl mx-auto px-8 py-8">{children}</div>
        </main>
      </body>
    </html>
  );
}
