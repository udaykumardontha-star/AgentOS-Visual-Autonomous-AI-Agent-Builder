"use client";

import { useEffect, useState } from "react";
import { AlertTriangle, CheckCircle2, CircleDot, ShieldCheck } from "lucide-react";
import { API_URL, api } from "@/lib/api";
import type { AgentRun, TraceEvent } from "@/lib/types";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";

export function LiveLogs({ run }: { run: AgentRun | null }) {
  const [events, setEvents] = useState<TraceEvent[]>([]);

  useEffect(() => {
    if (!run) return;
    setEvents([]);
    api.trace(run.id).then(setEvents).catch(() => setEvents([]));
    const source = new EventSource(`${API_URL}/runs/${run.id}/events`);
    source.addEventListener("trace", (message) => {
      setEvents((items) => [...items, JSON.parse((message as MessageEvent).data)]);
    });
    return () => source.close();
  }, [run]);

  return (
    <section className="h-[360px] border-t border-border bg-[#111827] text-white">
      <div className="flex h-12 items-center justify-between border-b border-white/10 px-4">
        <div className="flex items-center gap-2 text-sm font-semibold">
          <CircleDot className="h-4 w-4 text-accent" />
          Live Trace
        </div>
        {run ? <Badge className="bg-white/10 text-white">{run.status}</Badge> : <Badge className="bg-white/10 text-white">idle</Badge>}
      </div>
      <div className="h-[308px] overflow-auto px-4 py-3 font-mono text-xs">
        {events.map((event) => {
          const approvalId = String((event.payload?.approval_id as string | undefined) ?? "");
          return (
            <div key={event.id} className="mb-3 border-l-2 border-white/20 pl-3">
              <div className="mb-1 flex items-center gap-2 text-white/60">
                {event.event_type === "run_failed" ? <AlertTriangle className="h-3.5 w-3.5 text-red-300" /> : <CheckCircle2 className="h-3.5 w-3.5 text-teal-300" />}
                <span>{event.step_index}</span>
                <span>{event.event_type}</span>
                {event.node_id ? <span>{event.node_id}</span> : null}
              </div>
              <div className="whitespace-pre-wrap text-white/90">{event.message}</div>
              {event.event_type === "approval_required" && approvalId ? (
                <div className="mt-2 flex gap-2">
                  <Button size="sm" variant="secondary" onClick={() => api.approve(approvalId, true)}>
                    <ShieldCheck className="h-4 w-4" />
                    Approve
                  </Button>
                  <Button size="sm" variant="outline" className="border-white/20 bg-transparent text-white hover:bg-white/10" onClick={() => api.approve(approvalId, false)}>
                    Decline
                  </Button>
                </div>
              ) : null}
            </div>
          );
        })}
      </div>
    </section>
  );
}
