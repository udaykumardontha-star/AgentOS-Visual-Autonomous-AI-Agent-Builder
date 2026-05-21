"use client";

import { useCallback, useEffect, useMemo, useState } from "react";
import {
  Background,
  Connection,
  Controls,
  Edge,
  Handle,
  MiniMap,
  Node,
  NodeProps,
  Position,
  ReactFlow,
  addEdge,
  useEdgesState,
  useNodesState
} from "@xyflow/react";
import { Braces, Check, Code2, Database, Download, Mail, Play, Save, Upload } from "lucide-react";
import { api } from "@/lib/api";
import type { Agent, AgentRun } from "@/lib/types";
import { Button } from "@/components/ui/button";
import { Card } from "@/components/ui/card";
import { Input, Textarea } from "@/components/ui/input";
import { Badge } from "@/components/ui/badge";

const NODE_META = {
  trigger: { label: "Trigger", icon: Play, color: "border-l-secondary" },
  llm: { label: "LLM Think", icon: Braces, color: "border-l-primary" },
  tool: { label: "Tool Call", icon: Code2, color: "border-l-accent" },
  condition: { label: "Condition", icon: Check, color: "border-l-yellow-500" },
  output: { label: "Output", icon: Mail, color: "border-l-rose-500" }
};

const TOOL_OPTIONS = ["web_search", "scrape_page", "send_email", "execute_python", "query_database", "remember", "recall"];

function AgentNode({ data, selected }: NodeProps) {
  const kind = (data.kind as keyof typeof NODE_META) ?? "tool";
  const meta = NODE_META[kind];
  const Icon = meta.icon;
  return (
    <div className={`w-52 border-l-4 ${meta.color} px-3 py-3 ${selected ? "ring-2 ring-ring" : ""}`}>
      <Handle type="target" position={Position.Left} />
      <div className="flex items-center gap-2">
        <Icon className="h-4 w-4 text-muted-foreground" />
        <div className="min-w-0">
          <div className="truncate text-sm font-semibold">{String(data.label ?? meta.label)}</div>
          <div className="truncate text-xs text-muted-foreground">{meta.label}</div>
        </div>
      </div>
      <Handle type="source" position={Position.Right} />
    </div>
  );
}

const nodeTypes = { trigger: AgentNode, llm: AgentNode, tool: AgentNode, condition: AgentNode, output: AgentNode };

const defaultNodes: Node[] = [
  { id: "trigger", type: "trigger", position: { x: 80, y: 160 }, data: { kind: "trigger", label: "Trigger", config: {} } },
  { id: "think", type: "llm", position: { x: 340, y: 160 }, data: { kind: "llm", label: "LLM Think", config: { prompt: "Plan the task from the user input." } } },
  { id: "output", type: "output", position: { x: 600, y: 160 }, data: { kind: "output", label: "Output", config: { template: "Done: {last}" } } }
];

const defaultEdges: Edge[] = [
  { id: "trigger-think", source: "trigger", target: "think" },
  { id: "think-output", source: "think", target: "output" }
];

export function AgentCanvas({
  selectedAgent,
  onAgentSaved,
  onRunStarted
}: {
  selectedAgent: Agent | null;
  onAgentSaved: (agent: Agent) => void;
  onRunStarted: (run: AgentRun) => void;
}) {
  const [nodes, setNodes, onNodesChange] = useNodesState(defaultNodes);
  const [edges, setEdges, onEdgesChange] = useEdgesState(defaultEdges);
  const [selectedNodeId, setSelectedNodeId] = useState<string>("trigger");
  const [name, setName] = useState("Untitled Agent");
  const [description, setDescription] = useState("");
  const [runInput, setRunInput] = useState('{"topic":"agentic software","email":"demo@example.com"}');
  const [jsonBuffer, setJsonBuffer] = useState("");
  const selectedNode = nodes.find((node) => node.id === selectedNodeId);

  useEffect(() => {
    if (selectedAgent) {
      setName(selectedAgent.name);
      setDescription(selectedAgent.description);
      setNodes(selectedAgent.workflow.nodes);
      setEdges(selectedAgent.workflow.edges);
      setSelectedNodeId(selectedAgent.workflow.nodes[0]?.id ?? "");
      setJsonBuffer(JSON.stringify(selectedAgent.workflow, null, 2));
    }
  }, [selectedAgent, setEdges, setNodes]);

  const onConnect = useCallback((connection: Connection) => setEdges((items) => addEdge(connection, items)), [setEdges]);

  const addNode = (kind: keyof typeof NODE_META) => {
    const id = `${kind}-${Date.now()}`;
    setNodes((items) => [
      ...items,
      {
        id,
        type: kind,
        position: { x: 120 + items.length * 80, y: 260 + (items.length % 3) * 80 },
        data: { kind, label: NODE_META[kind].label, config: kind === "tool" ? { tool: "web_search", args: { query: "{topic}" } } : {} }
      }
    ]);
    setSelectedNodeId(id);
  };

  const updateConfig = (field: string, value: string) => {
    setNodes((items) =>
      items.map((node) => {
        if (node.id !== selectedNodeId) return node;
        const config = { ...((node.data.config as Record<string, unknown>) ?? {}) };
        config[field] = field === "args" ? safeJson(value) : value;
        return { ...node, data: { ...node.data, config } };
      })
    );
  };

  const updateLabel = (value: string) => {
    setNodes((items) => items.map((node) => (node.id === selectedNodeId ? { ...node, data: { ...node.data, label: value } } : node)));
  };

  const workflow = useMemo(() => ({ nodes, edges }), [nodes, edges]);

  const save = async () => {
    const payload = { name, description, workflow };
    const saved = selectedAgent ? await api.updateAgent({ id: selectedAgent.id, ...payload }) : await api.createAgent(payload);
    onAgentSaved(saved);
  };

  const start = async () => {
    const agent = selectedAgent ?? (await api.createAgent({ name, description, workflow }));
    onAgentSaved(agent);
    const run = await api.startRun(agent.id, safeJson(runInput));
    onRunStarted(run);
  };

  const exportJson = () => setJsonBuffer(JSON.stringify(workflow, null, 2));

  const importJson = () => {
    const parsed = safeJson(jsonBuffer) as { nodes?: Node[]; edges?: Edge[] };
    if (parsed.nodes && parsed.edges) {
      setNodes(parsed.nodes);
      setEdges(parsed.edges);
      setSelectedNodeId(parsed.nodes[0]?.id ?? "");
    }
  };

  const config = (selectedNode?.data.config as Record<string, unknown>) ?? {};
  const kind = selectedNode?.data.kind as keyof typeof NODE_META | undefined;

  return (
    <div className="grid min-h-[calc(100vh-72px)] grid-cols-[280px_minmax(520px,1fr)_320px] border-t border-border">
      <aside className="border-r border-border bg-white p-4">
        <div className="space-y-3">
          <Input value={name} onChange={(event) => setName(event.target.value)} aria-label="Agent name" />
          <Textarea value={description} onChange={(event) => setDescription(event.target.value)} aria-label="Agent description" className="min-h-20" />
          <div className="grid grid-cols-2 gap-2">
            {(Object.keys(NODE_META) as Array<keyof typeof NODE_META>).map((kind) => {
              const Icon = NODE_META[kind].icon;
              return (
                <Button key={kind} variant="outline" size="sm" onClick={() => addNode(kind)} title={`Add ${NODE_META[kind].label}`}>
                  <Icon className="h-4 w-4" />
                  {NODE_META[kind].label}
                </Button>
              );
            })}
          </div>
          <div className="flex gap-2">
            <Button onClick={save} className="flex-1">
              <Save className="h-4 w-4" />
              Save
            </Button>
            <Button onClick={start} variant="secondary" className="flex-1">
              <Play className="h-4 w-4" />
              Run
            </Button>
          </div>
          <Textarea value={runInput} onChange={(event) => setRunInput(event.target.value)} className="min-h-28 font-mono text-xs" aria-label="Run input JSON" />
          <div className="flex gap-2">
            <Button onClick={exportJson} variant="outline" size="sm" title="Export JSON">
              <Download className="h-4 w-4" />
            </Button>
            <Button onClick={importJson} variant="outline" size="sm" title="Import JSON">
              <Upload className="h-4 w-4" />
            </Button>
          </div>
          <Textarea value={jsonBuffer} onChange={(event) => setJsonBuffer(event.target.value)} className="min-h-48 font-mono text-xs" aria-label="Workflow JSON" />
        </div>
      </aside>

      <main className="relative bg-[linear-gradient(0deg,hsl(var(--muted))_1px,transparent_1px),linear-gradient(90deg,hsl(var(--muted))_1px,transparent_1px)] bg-[size:24px_24px]">
        <ReactFlow
          nodes={nodes}
          edges={edges}
          nodeTypes={nodeTypes}
          onNodesChange={onNodesChange}
          onEdgesChange={onEdgesChange}
          onConnect={onConnect}
          onNodeClick={(_, node) => setSelectedNodeId(node.id)}
          fitView
        >
          <Background />
          <Controls />
          <MiniMap pannable zoomable />
        </ReactFlow>
      </main>

      <aside className="border-l border-border bg-white p-4">
        <div className="mb-3 flex items-center justify-between">
          <h2 className="text-sm font-semibold">Node</h2>
          {kind ? <Badge>{NODE_META[kind].label}</Badge> : null}
        </div>
        {selectedNode ? (
          <div className="space-y-3">
            <Input value={String(selectedNode.data.label ?? "")} onChange={(event) => updateLabel(event.target.value)} aria-label="Node label" />
            {kind === "llm" ? <Textarea value={String(config.prompt ?? "")} onChange={(event) => updateConfig("prompt", event.target.value)} aria-label="Prompt" /> : null}
            {kind === "tool" ? (
              <>
                <select
                  value={String(config.tool ?? "web_search")}
                  onChange={(event) => updateConfig("tool", event.target.value)}
                  className="h-10 w-full rounded-md border border-input bg-white px-3 text-sm outline-none focus:ring-2 focus:ring-ring"
                  aria-label="Tool"
                >
                  {TOOL_OPTIONS.map((tool) => (
                    <option key={tool} value={tool}>
                      {tool}
                    </option>
                  ))}
                </select>
                <Textarea value={JSON.stringify(config.args ?? {}, null, 2)} onChange={(event) => updateConfig("args", event.target.value)} className="min-h-40 font-mono text-xs" aria-label="Tool args" />
              </>
            ) : null}
            {kind === "condition" ? <Input value={String(config.expression ?? "True")} onChange={(event) => updateConfig("expression", event.target.value)} aria-label="Condition expression" /> : null}
            {kind === "output" ? <Textarea value={String(config.template ?? "")} onChange={(event) => updateConfig("template", event.target.value)} aria-label="Output template" /> : null}
            <Card className="p-3">
              <div className="flex items-center gap-2 text-xs text-muted-foreground">
                <Database className="h-4 w-4" />
                {nodes.length} nodes, {edges.length} edges
              </div>
            </Card>
          </div>
        ) : (
          <div className="text-sm text-muted-foreground">Select a node</div>
        )}
      </aside>
    </div>
  );
}

function safeJson(value: string) {
  try {
    return JSON.parse(value);
  } catch {
    return {};
  }
}
