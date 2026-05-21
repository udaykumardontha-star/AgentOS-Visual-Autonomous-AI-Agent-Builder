"use client";

import { useEffect, useState } from "react";
import { RotateCcw } from "lucide-react";
import { api } from "@/lib/api";
import type { AgentRun, TraceEvent } from "@/lib/types";
import { Card } from "@/components/ui/card";
import { Button } from "@/components/ui/button";

export function TraceReplay({ run }: { run: AgentRun | null }) {
  const [trace, setTrace] = useState<TraceEvent[]>([]);

  useEffect(() => {
    if (run) api.trace(run.id).then(setTrace).catch(() => setTrace([]));
  }, [run]);

  if (!run) return <div className="p-4 text-sm text-muted-foreground">No run selected</div>;

  return (
    <div className="p-4">
      <div className="mb-4 flex items-center justify-between">
        <div>
          <h2 className="text-sm font-semibold">Replay</h2>
          <div className="text-xs text-muted-foreground">{run.id}</div>
        </div>
        <Button variant="outline" size="sm" onClick={() => api.trace(run.id).then(setTrace)}>
          <RotateCcw className="h-4 w-4" />
          Refresh
        </Button>
      </div>
      <div className="space-y-3">
        {trace.map((event) => (
          <Card key={event.id} className="p-3">
            <div className="mb-1 flex items-center justify-between text-xs text-muted-foreground">
              <span>{event.step_index} / {event.event_type}</span>
              <span>{new Date(event.created_at).toLocaleTimeString()}</span>
            </div>
            <div className="text-sm">{event.message}</div>
          </Card>
        ))}
      </div>
    </div>
  );
}
