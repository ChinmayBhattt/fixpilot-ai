"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { useParams } from "next/navigation";
import { ArrowLeft, CheckCircle2 } from "lucide-react";
import { apiFetch } from "@/lib/api";

interface TimelineEvent {
  previous_state: string | null;
  new_state: string;
  trigger_event: string;
  actor: string;
  error_details: string | null;
  created_at: string | null;
}

interface TicketDetail {
  id: string;
  ticket_code: string;
  title: string;
  description: string;
  reporter_email: string;
  affected_url: string | null;
  reported_http_status: number | null;
  severity: string;
  category: string | null;
  status: string;
  timeline: TimelineEvent[];
}

export default function TicketDetailPage() {
  const params = useParams<{ id: string }>();
  const [ticket, setTicket] = useState<TicketDetail | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (!params?.id) return;
    apiFetch<TicketDetail>(`/api/v1/tickets/${params.id}`)
      .then(setTicket)
      .catch((e) => setError(e.message));
  }, [params?.id]);

  if (error) return <div className="text-sm text-red-400">Error: {error}</div>;
  if (!ticket) return <div className="text-sm text-zinc-500">Loading ticket...</div>;

  return (
    <div className="space-y-6">
      <Link href="/" className="inline-flex items-center gap-1.5 text-xs text-zinc-400 hover:text-zinc-200">
        <ArrowLeft className="w-3.5 h-3.5" />
        Back to Overview
      </Link>

      <div className="flex items-start justify-between gap-4">
        <div>
          <p className="text-xs font-mono text-zinc-400">{ticket.ticket_code} · {ticket.category || "UNCLASSIFIED"}</p>
          <h1 className="text-xl font-semibold mt-1">{ticket.title}</h1>
          <p className="text-xs text-zinc-500 mt-1">
            Reporter: {ticket.reporter_email} · Severity: {ticket.severity}
            {ticket.affected_url ? ` · URL: ${ticket.affected_url}` : ""}
          </p>
        </div>
        <span className="text-xs font-medium px-2.5 py-1 rounded-full border border-zinc-700 bg-zinc-800">{ticket.status}</span>
      </div>

      <div className="rounded-lg border border-zinc-800 bg-[#111114] p-5">
        <h2 className="text-xs uppercase tracking-wider text-zinc-500 mb-2">Sanitized Report</h2>
        <pre className="text-sm text-zinc-200 whitespace-pre-wrap font-sans">{ticket.description}</pre>
      </div>

      <div className="rounded-lg border border-zinc-800 bg-[#111114] p-5">
        <h2 className="text-sm font-medium mb-4">Live Execution Timeline</h2>
        <ol className="space-y-3 border-l border-zinc-800 pl-4">
          {ticket.timeline.map((evt, idx) => (
            <li key={idx} className="relative">
              <CheckCircle2 className="w-3.5 h-3.5 text-emerald-500 absolute -left-[23px] top-1 bg-[#111114]" />
              <div className="flex items-center justify-between gap-4">
                <p className="text-sm font-medium">
                  {evt.previous_state ? `${evt.previous_state} → ` : ""}
                  <span className="text-emerald-400">{evt.new_state}</span>
                </p>
                <span className="text-[11px] text-zinc-500 font-mono">{evt.actor}</span>
              </div>
              <p className="text-xs text-zinc-400 mt-0.5">{evt.trigger_event}</p>
              {evt.error_details && <p className="text-xs text-red-400 mt-0.5">{evt.error_details}</p>}
            </li>
          ))}
        </ol>
      </div>
    </div>
  );
}
