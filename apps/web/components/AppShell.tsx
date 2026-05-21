"use client";

import { useEffect, useState } from "react";
import { Boxes, GitBranch, History, LayoutDashboard, RefreshCcw } from "lucide-react";
import { AgentCanvas } from "@/components/AgentCanvas";
import { Dashboard } from "@/components/Dashboard";
import { LiveLogs } from "@/components/LiveLogs";
import { TraceReplay } from "@/components/TraceReplay";
import { Button } from "@/components/ui/button";
import { api } from "@/lib/api";
import type { Agent, AgentRun } from "@/lib/types";

type View = "builder" | "monitor" | "replay";

export function AppShell() {
  const [view, setView] = useState<View>("builder");
  const [agents, setAgents] = useState<Agent[]>([]);
  const [runs, setRuns] = useState<AgentRun[]>([]);
  const [selectedAgent, setSelectedAgent] = useState<Agent | null>(null);
  const [selectedRun, setSelectedRun] = useState<AgentRun | null>(null);

  const refresh = async () => {
    const [agentList, runList] = await Promise.all([api.agents(), api.runs()]);
    setAgents(agentList);
    setRuns(runList);
    setSelectedAgent((current) => current ?? agentList[0] ?? null);
    setSelectedRun((current) => current ?? runList[0] ?? null);
  };

  useEffect(() => {
    refresh().catch(() => undefined);
    const timer = setInterval(() => refresh().catch(() => undefined), 6000);
    return () => clearInterval(timer);
  }, []);

  return (
    <div className="min-h-screen">
      <header className="flex h-[72px] items-center justify-between border-b border-border bg-white px-4">
        <div className="flex items-center gap-3">
          <div className="flex h-10 w-10 items-center justify-center rounded-md bg-primary text-primary-foreground">
            <Boxes className="h-5 w-5" />
          </div>
          <div>
            <h1 className="text-lg font-semibold">AgentOS</h1>
            <p className="text-xs text-muted-foreground">Visual Autonomous AI Agent Builder</p>
          </div>
        </div>
        <nav className="flex items-center gap-2">
          <Button variant={view === "builder" ? "primary" : "outline"} size="sm" onClick={() => setView("builder")}>
            <GitBranch className="h-4 w-4" />
            Builder
          </Button>
          <Button variant={view === "monitor" ? "primary" : "outline"} size="sm" onClick={() => setView("monitor")}>
            <LayoutDashboard className="h-4 w-4" />
            Monitor
          </Button>
          <Button variant={view === "replay" ? "primary" : "outline"} size="sm" onClick={() => setView("replay")}>
            <History className="h-4 w-4" />
            Replay
          </Button>
          <Button variant="ghost" size="icon" onClick={() => refresh()} title="Refresh">
            <RefreshCcw className="h-4 w-4" />
          </Button>
        </nav>
      </header>

      {view === "builder" ? (
        <>
          <AgentCanvas
            selectedAgent={selectedAgent}
            onAgentSaved={(agent) => {
              setSelectedAgent(agent);
              refresh().catch(() => undefined);
            }}
            onRunStarted={(run) => {
              setSelectedRun(run);
              setView("monitor");
              refresh().catch(() => undefined);
            }}
          />
          <LiveLogs run={selectedRun} />
        </>
      ) : null}
      {view === "monitor" ? (
        <>
          <Dashboard
            agents={agents}
            runs={runs}
            onSelectAgent={(agent) => {
              setSelectedAgent(agent);
              setView("builder");
            }}
            onSelectRun={(run) => setSelectedRun(run)}
          />
          <LiveLogs run={selectedRun} />
        </>
      ) : null}
      {view === "replay" ? <TraceReplay run={selectedRun} /> : null}
    </div>
  );
}
