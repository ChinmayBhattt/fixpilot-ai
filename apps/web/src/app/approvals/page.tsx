"use client";

import { useEffect, useState } from "react";
import { Check, MessageSquare, ShieldCheck, X } from "lucide-react";
import { apiFetch } from "@/lib/api";

interface PlanItem {
  id: string;
  ticket_code: string | null;
  title: string | null;
  version: number;
  status: string;
  root_cause: string;
  expected_files: string[];
  risk_level: string;
  branch_name: string;
  selected_agent: string;
  plan_markdown: string;
}

export default function ApprovalsPage() {
  const [plans, setPlans] = useState<PlanItem[]>([]);
  const [token, setToken] = useState("");
  const [feedback, setFeedback] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);

  async function load() {
    setError(null);
    try {
      const data = await apiFetch<PlanItem[]>("/api/v1/plans");
      setPlans(data);
    } catch (e: any) {
      setError(e.message);
    }
  }

  useEffect(() => {
    load();
    const params = new URLSearchParams(window.location.search);
    const t = params.get("token");
    if (t) setToken(t);
  }, []);

  async function decide(planId: string, action: "approve" | "reject" | "request-changes") {
    setFeedback(null);
    setError(null);
    try {
      const res = await apiFetch<{ plan_status: string; ticket_status: string }>(`/api/v1/plans/${planId}/${action}`, {
        method: "POST",
        body: JSON.stringify({ token, admin_id: "admin" }),
      });
      setFeedback(`Decision recorded: ${res.plan_status} (Ticket → ${res.ticket_status})`);
      load();
    } catch (e: any) {
      setError(e.message);
    }
  }

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-semibold tracking-tight">Approval Center</h1>
        <p className="text-sm text-zinc-400 mt-1 flex items-center gap-1.5">
          <ShieldCheck className="w-4 h-4 text-emerald-500" />
          Single-use cryptographic POST approval required — opening links never executes code.
        </p>
      </div>

      <div className="rounded-lg border border-zinc-800 bg-[#111114] p-4">
        <label className="text-xs text-zinc-400 block mb-1.5">Single-Use Approval Token</label>
        <input
          value={token}
          onChange={(e) => setToken(e.target.value)}
          placeholder="Paste token from admin approval email link..."
          className="w-full rounded-md border border-zinc-800 bg-zinc-950 px-3 py-2 text-xs font-mono focus:outline-none focus:border-zinc-600"
        />
      </div>

      {feedback && <div className="rounded-md border border-emerald-500/30 bg-emerald-500/10 px-4 py-2.5 text-xs text-emerald-300">{feedback}</div>}
      {error && <div className="rounded-md border border-red-500/30 bg-red-500/10 px-4 py-2.5 text-xs text-red-300">{error}</div>}

      {plans.length === 0 ? (
        <div className="rounded-lg border border-zinc-800 bg-[#111114] p-10 text-center text-sm text-zinc-500">
          No implementation plans yet.
        </div>
      ) : (
        <div className="space-y-4">
          {plans.map((p) => (
            <div key={p.id} className="rounded-lg border border-zinc-800 bg-[#111114] p-5 space-y-4">
              <div className="flex items-start justify-between gap-4">
                <div>
                  <p className="text-xs font-mono text-zinc-400">
                    {p.ticket_code} · v{p.version} · Branch: {p.branch_name} · Agent: {p.selected_agent}
                  </p>
                  <h2 className="text-base font-medium mt-1">{p.title || "Implementation Plan"}</h2>
                </div>
                <span className="text-[11px] font-medium px-2 py-0.5 rounded-full border border-zinc-700 bg-zinc-800 text-zinc-200">
                  {p.status}
                </span>
              </div>

              <div className="text-sm text-zinc-300 bg-zinc-950 border border-zinc-800 rounded-md p-3">
                <p className="text-xs text-zinc-500 mb-1">Root Cause</p>
                {p.root_cause}
              </div>

              <div className="text-xs text-zinc-400">
                <span className="font-medium text-zinc-300">Expected Files:</span>{" "}
                {p.expected_files.map((f) => (
                  <code key={f} className="bg-zinc-900 border border-zinc-800 px-1.5 py-0.5 rounded mr-1.5">
                    {f}
                  </code>
                ))}
              </div>

              {p.status === "AWAITING_APPROVAL" && (
                <div className="flex items-center gap-2 pt-2">
                  <button
                    onClick={() => decide(p.id, "approve")}
                    className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-md bg-emerald-600 hover:bg-emerald-500 text-white text-xs font-medium"
                  >
                    <Check className="w-3.5 h-3.5" />
                    Approve &amp; Execute
                  </button>
                  <button
                    onClick={() => decide(p.id, "request-changes")}
                    className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-md border border-zinc-700 bg-zinc-900 hover:bg-zinc-800 text-xs"
                  >
                    <MessageSquare className="w-3.5 h-3.5" />
                    Request Changes
                  </button>
                  <button
                    onClick={() => decide(p.id, "reject")}
                    className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-md border border-red-500/30 bg-red-500/10 hover:bg-red-500/20 text-red-300 text-xs"
                  >
                    <X className="w-3.5 h-3.5" />
                    Reject
                  </button>
                </div>
              )}
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
