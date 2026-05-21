import type { Edge, Node } from "@xyflow/react";

export type Agent = {
  id: string;
  name: string;
  description: string;
  workflow: { nodes: Node[]; edges: Edge[] };
  created_at: string;
};

export type AgentRun = {
  id: string;
  agent_id: string;
  input: Record<string, unknown>;
  status: string;
  result: Record<string, unknown> | null;
  token_usage: number;
  cost_usd_cents: number;
  created_at: string;
  updated_at: string;
};

export type TraceEvent = {
  id: string;
  run_id: string;
  step_index: number;
  event_type: string;
  node_id: string | null;
  message: string;
  payload: Record<string, unknown>;
  created_at: string;
};
