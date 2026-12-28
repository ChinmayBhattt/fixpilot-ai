"use client";

import { useEffect, useState } from "react";
import { apiFetch } from "@/lib/api";

interface IntegrationItem {
  name: string;
  category: string;
  status: string;
  free_tier: boolean;
}

const BADGE: Record<string, string> = {
  CONNECTED: "bg-emerald-500/10 text-emerald-400 border-emerald-500/30",
  AWAITING_CREDENTIALS: "bg-amber-500/10 text-amber-400 border-amber-500/30",
  AWAITING_CONFIG: "bg-sky-500/10 text-sky-400 border-sky-500/30",
  PAID_PROVIDER_DISABLED: "bg-zinc-800 text-zinc-400 border-zinc-700",
  UNSUPPORTED_IN_MVP: "bg-zinc-900 text-zinc-500 border-zinc-800",
};

export default function IntegrationsPage() {
  const [items, setItems] = useState<IntegrationItem[]>([]);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    apiFetch<IntegrationItem[]>("/api/v1/integrations")
      .then(setItems)
      .catch((e) => setError(e.message));
  }, []);

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-semibold tracking-tight">Integrations</h1>
        <p className="text-sm text-zinc-400 mt-1">
          Truthful, environment-backed status for every provider. Paid APIs stay disabled in <code>FREE_ONLY</code> mode.
        </p>
      </div>

      {error && <div className="text-sm text-amber-300">Error loading integrations: {error}</div>}

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
        {items.map((item) => (
          <div key={item.name} className="rounded-lg border border-zinc-800 bg-[#111114] p-4 flex flex-col justify-between gap-3">
            <div>
              <p className="text-[11px] uppercase tracking-wider text-zinc-500">{item.category}</p>
              <h3 className="text-sm font-medium mt-0.5">{item.name}</h3>
            </div>
            <div className="flex items-center justify-between gap-2">
              <span className={`text-[10px] font-medium px-2 py-0.5 rounded-full border ${BADGE[item.status] || BADGE.UNSUPPORTED_IN_MVP}`}>
                {item.status}
              </span>
              <span className="text-[10px] text-zinc-500">{item.free_tier ? "Free-tier compatible" : "Paid API"}</span>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
