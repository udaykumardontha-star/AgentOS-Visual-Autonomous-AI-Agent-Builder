"use client";

import { useEffect, useState } from "react";
import { Activity, BarChart3, Clock, DollarSign } from "lucide-react";
import { Bar, BarChart, CartesianGrid, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import { api } from "@/lib/api";
import type { Agent, AgentRun } from "@/lib/types";
import { Card } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";

type Metrics = {
  agents: number;
  runs: number;
  by_status: Record<string, number>;
  token_usage: number;
  cost_usd_cents: number;
};

export function Dashboard({ agents, runs, onSelectAgent, onSelectRun }: { agents: Agent[]; runs: AgentRun[]; onSelectAgent: (agent: Agent) => void; onSelectRun: (run: AgentRun) => void }) {
  const [metrics, setMetrics] = useState<Metrics>({ agents: 0, runs: 0, by_status: {}, token_usage: 0, cost_usd_cents: 0 });

  useEffect(() => {
    api.metrics().then(setMetrics).catch(() => undefined);
  }, [runs.length, agents.length]);

  const chartData = Object.entries(metrics.by_status ?? {}).map(([status, count]) => ({ status, count }));

  return (
    <div className="grid grid-cols-[320px_1fr_360px] gap-4 p-4">
      <section className="space-y-3">
        <h2 className="text-sm font-semibold">Agents</h2>
        {agents.map((agent) => (
          <Card key={agent.id} className="cursor-pointer p-3 hover:border-primary" onClick={() => onSelectAgent(agent)}>
            <div className="font-medium">{agent.name}</div>
            <div className="mt-1 line-clamp-2 text-xs text-muted-foreground">{agent.description}</div>
          </Card>
        ))}
      </section>
      <section className="space-y-4">
        <div className="grid grid-cols-4 gap-3">
          <Metric icon={Activity} label="Agents" value={metrics.agents} />
          <Metric icon={Clock} label="Runs" value={metrics.runs} />
          <Metric icon={BarChart3} label="Tokens" value={metrics.token_usage} />
          <Metric icon={DollarSign} label="Cost" value={`$${(metrics.cost_usd_cents / 100).toFixed(2)}`} />
        </div>
        <Card className="h-72 p-4">
          <div className="mb-3 text-sm font-semibold">Success / Failure</div>
          <ResponsiveContainer width="100%" height="85%">
            <BarChart data={chartData}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis dataKey="status" />
              <YAxis allowDecimals={false} />
              <Tooltip />
              <Bar dataKey="count" fill="hsl(var(--primary))" radius={[4, 4, 0, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </Card>
      </section>
      <section className="space-y-3">
        <h2 className="text-sm font-semibold">Execution History</h2>
        {runs.map((run) => (
          <Card key={run.id} className="cursor-pointer p-3 hover:border-primary" onClick={() => onSelectRun(run)}>
            <div className="flex items-center justify-between gap-3">
              <div className="truncate text-sm font-medium">{run.id}</div>
              <Badge>{run.status}</Badge>
            </div>
            <div className="mt-2 text-xs text-muted-foreground">{new Date(run.created_at).toLocaleString()}</div>
          </Card>
        ))}
      </section>
    </div>
  );
}

function Metric({ icon: Icon, label, value }: { icon: typeof Activity; label: string; value: string | number }) {
  return (
    <Card className="p-3">
      <div className="flex items-center gap-2 text-xs text-muted-foreground">
        <Icon className="h-4 w-4" />
        {label}
      </div>
      <div className="mt-2 text-2xl font-semibold">{value}</div>
    </Card>
  );
}
