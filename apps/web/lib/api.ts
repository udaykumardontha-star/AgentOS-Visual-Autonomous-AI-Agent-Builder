import type { Agent, AgentRun, TraceEvent } from "./types";

export const API_URL = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000/api";

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const response = await fetch(`${API_URL}${path}`, {
    ...init,
    headers: { "Content-Type": "application/json", ...(init?.headers ?? {}) },
    cache: "no-store"
  });
  if (!response.ok) throw new Error(await response.text());
  return response.json();
}

export const api = {
  agents: () => request<Agent[]>("/agents"),
  createAgent: (agent: Pick<Agent, "name" | "description" | "workflow">) =>
    request<Agent>("/agents", { method: "POST", body: JSON.stringify(agent) }),
  updateAgent: (agent: Pick<Agent, "id" | "name" | "description" | "workflow">) =>
    request<Agent>(`/agents/${agent.id}`, { method: "PUT", body: JSON.stringify(agent) }),
  runs: () => request<AgentRun[]>("/runs"),
  startRun: (agentId: string, input: Record<string, unknown>) =>
    request<AgentRun>(`/agents/${agentId}/runs`, { method: "POST", body: JSON.stringify({ input }) }),
  trace: (runId: string) => request<TraceEvent[]>(`/runs/${runId}/trace`),
  metrics: () => request<{ agents: number; runs: number; by_status: Record<string, number>; token_usage: number; cost_usd_cents: number }>("/metrics/summary"),
  approve: (approvalId: string, approved: boolean) =>
    request(`/approvals/${approvalId}`, { method: "POST", body: JSON.stringify({ approved }) })
};
