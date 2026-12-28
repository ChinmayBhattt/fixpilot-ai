"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { AlertTriangle, CheckCircle2, Clock, Power, RefreshCw, Send, ShieldAlert } from "lucide-react";
import { apiFetch } from "@/lib/api";

interface OverviewData {
  organization: string;
  billing_mode: string;
  kill_switch_enabled: boolean;
  metrics: {
    total_issues: number;
    resolved_issues: number;
    user_side_resolutions: number;
    pending_approvals: number;
    security_reviews: number;
    active_investigations: number;
    active_coding_agents: number;
    successful_deployments: number;
    rollbacks: number;
    total_input_tokens: number;
    total_output_tokens: number;
    estimated_cost_usd: number;
  };
}

interface TicketSummary {
  id: string;
  ticket_code: string;
  title: string;
  severity: string;
  category: string | null;
  status: string;
  reported_http_status: number | null;
  security_sensitive: boolean;
  created_at: string | null;
}

const STATUS_STYLE: Record<string, string> = {
  RESOLVED: "bg-emerald-500/10 text-emerald-400 border-emerald-500/30",
  AWAITING_APPROVAL: "bg-amber-500/10 text-amber-400 border-amber-500/30",
  SECURITY_REVIEW_REQUIRED: "bg-red-500/10 text-red-400 border-red-500/30",
  ROLLED_BACK: "bg-orange-500/10 text-orange-400 border-orange-500/30",
  QUEUED: "bg-sky-500/10 text-sky-400 border-sky-500/30",
};

export default function OverviewPage() {
  const [overview, setOverview] = useState<OverviewData | null>(null);
  const [tickets, setTickets] = useState<TicketSummary[]>([]);
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(true);
  const [subject, setSubject] = useState("Unable to submit hackathon project (500)");
  const [body, setBody] = useState("Clicking Submit on /api/projects/submit throws HTTP 500 Internal Server Error.");
  const [ingestMsg, setIngestMsg] = useState<string | null>(null);

  async function load() {
    setLoading(true);
    setError(null);
    try {
      const [ov, tk] = await Promise.all([
        apiFetch<OverviewData>("/api/v1/overview"),
        apiFetch<TicketSummary[]>("/api/v1/tickets"),
      ]);
      setOverview(ov);
      setTickets(tk);
    } catch (e: any) {
      setError(e.message || "Backend API unreachable");
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    load();
  }, []);

  async function toggleKillSwitch() {
    if (!overview) return;
    await apiFetch("/api/v1/admin/kill-switch", {
      method: "POST",
      body: JSON.stringify({ enabled: !overview.kill_switch_enabled }),
    });
    load();
  }

  async function simulateEmail(e: React.FormEvent) {
    e.preventDefault();
    setIngestMsg(null);
    try {
      const created = await apiFetch<{ ticket_code: string; id: string; status: string }>("/api/v1/tickets/ingest-email", {
        method: "POST",
        body: JSON.stringify({
          provider: "dashboard_test",
          message_id: `msg-${Date.now()}`,
          sender: "participant@example.com",
          subject,
          body_text: body,
        }),
      });
      const inv = await apiFetch<{ ticket_status: string; classification: string; approval_token?: string }>(
        `/api/v1/tickets/${created.id}/investigate`,
        { method: "POST", body: JSON.stringify({ base_commit_sha: "HEAD" }) }
      );
      setIngestMsg(
        `Created ${created.ticket_code} → ${inv.classification} (${inv.ticket_status})` +
          (inv.approval_token ? " — ready in Approval Center!" : "")
      );
      load();
    } catch (err: any) {
      setIngestMsg(`Error: ${err.message}`);
    }
  }

  const m = overview?.metrics;

  return (
    <div className="space-y-8">
      <div className="flex items-start justify-between gap-4">
        <div>
          <h1 className="text-2xl font-semibold tracking-tight">Overview</h1>
          <p className="text-sm text-zinc-400 mt-1">
            {overview ? `${overview.organization} · Billing Guardrail: ${overview.billing_mode}` : "Control Plane Dashboard"}
          </p>
        </div>
        <div className="flex items-center gap-2">
          <button
            onClick={load}
            className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-md border border-zinc-800 bg-zinc-900 hover:bg-zinc-800 text-xs font-medium"
          >
            <RefreshCw className={`w-3.5 h-3.5 ${loading ? "animate-spin" : ""}`} />
            Refresh
          </button>
          {overview && (
            <button
              onClick={toggleKillSwitch}
              className={`inline-flex items-center gap-1.5 px-3 py-1.5 rounded-md border text-xs font-medium ${
                overview.kill_switch_enabled
                  ? "border-red-500/40 bg-red-500/15 text-red-300"
                  : "border-zinc-800 bg-zinc-900 text-zinc-300 hover:bg-zinc-800"
              }`}
            >
              <Power className="w-3.5 h-3.5" />
              Kill Switch: {overview.kill_switch_enabled ? "ON" : "OFF"}
            </button>
          )}
        </div>
      </div>

      {error && (
        <div className="rounded-lg border border-amber-500/30 bg-amber-500/10 px-4 py-3 text-sm text-amber-200 flex items-center gap-2">
          <AlertTriangle className="w-4 h-4 shrink-0" />
          <span>API offline ({error}). Start FastAPI with <code>uvicorn app.main:app --port 8000</code>.</span>
        </div>
      )}

      <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
        <MetricCard label="Total Issues" value={m?.total_issues ?? 0} icon={<Clock className="w-4 h-4 text-zinc-400" />} />
        <MetricCard label="Pending Approvals" value={m?.pending_approvals ?? 0} icon={<AlertTriangle className="w-4 h-4 text-amber-400" />} />
        <MetricCard label="Resolved" value={m?.resolved_issues ?? 0} icon={<CheckCircle2 className="w-4 h-4 text-emerald-400" />} />
        <MetricCard label="Security Reviews" value={m?.security_reviews ?? 0} icon={<ShieldAlert className="w-4 h-4 text-red-400" />} />
      </div>

      <section className="rounded-lg border border-zinc-800 bg-[#111114] p-5">
        <h2 className="text-sm font-medium">Trigger End-to-End Bug Pipeline (Local Test)</h2>
        <p className="text-xs text-zinc-400 mt-0.5">
          Ingests a normalized email, runs the verification engine, classifies the issue, and routes to user reply, security review, or Admin Approval Center.
        </p>
        <form onSubmit={simulateEmail} className="mt-4 grid gap-3">
          <input
            value={subject}
            onChange={(e) => setSubject(e.target.value)}
            className="w-full rounded-md border border-zinc-800 bg-zinc-950 px-3 py-2 text-sm focus:outline-none focus:border-zinc-600"
            placeholder="Email subject"
          />
          <textarea
            value={body}
            onChange={(e) => setBody(e.target.value)}
            rows={2}
            className="w-full rounded-md border border-zinc-800 bg-zinc-950 px-3 py-2 text-sm focus:outline-none focus:border-zinc-600"
            placeholder="Bug description, URL, HTTP status..."
          />
          <div className="flex items-center gap-3">
            <button
              type="submit"
              className="inline-flex items-center gap-1.5 px-3.5 py-2 rounded-md bg-zinc-100 text-zinc-950 hover:bg-white text-xs font-medium"
            >
              <Send className="w-3.5 h-3.5" />
              Ingest &amp; Investigate
            </button>
            {ingestMsg && <span className="text-xs text-emerald-400">{ingestMsg}</span>}
          </div>
        </form>
      </section>

      <section className="rounded-lg border border-zinc-800 bg-[#111114] overflow-hidden">
        <div className="px-5 py-3.5 border-b border-zinc-800 flex items-center justify-between">
          <h2 className="text-sm font-medium">Recent Tickets</h2>
          <span className="text-xs text-zinc-500">{tickets.length} total</span>
        </div>
        {tickets.length === 0 ? (
          <div className="px-5 py-10 text-center text-sm text-zinc-500">
            No tickets yet. Ingest a test email above to start the autonomous workflow.
          </div>
        ) : (
          <div className="divide-y divide-zinc-800/80">
            {tickets.map((t) => (
              <Link
                key={t.id}
                href={`/tickets/${t.id}`}
                className="px-5 py-3.5 flex items-center justify-between gap-4 hover:bg-zinc-900/60 transition-colors"
              >
                <div className="min-w-0">
                  <div className="flex items-center gap-2">
                    <span className="text-xs font-mono text-zinc-400">{t.ticket_code}</span>
                    <span className="text-sm font-medium truncate">{t.title}</span>
                  </div>
                  <p className="text-xs text-zinc-500 mt-0.5">
                    {t.category || "UNCLASSIFIED"} · Severity: {t.severity}
                    {t.reported_http_status ? ` · HTTP ${t.reported_http_status}` : ""}
                  </p>
                </div>
                <span
                  className={`shrink-0 text-[11px] font-medium px-2 py-0.5 rounded-full border ${
                    STATUS_STYLE[t.status] || "bg-zinc-800 text-zinc-300 border-zinc-700"
                  }`}
                >
                  {t.status}
                </span>
              </Link>
            ))}
          </div>
        )}
      </section>
    </div>
  );
}

function MetricCard({ label, value, icon }: { label: string; value: number; icon: React.ReactNode }) {
  return (
    <div className="rounded-lg border border-zinc-800 bg-[#111114] p-4">
      <div className="flex items-center justify-between text-xs text-zinc-400">
        <span>{label}</span>
        {icon}
      </div>
      <p className="text-2xl font-semibold mt-2 tabular-nums">{value}</p>
    </div>
  );
}
