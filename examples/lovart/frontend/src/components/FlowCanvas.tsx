import React from "react";
import ReactFlow, {
  Background,
  Controls,
  Edge,
  MiniMap,
  Node,
  NodeProps,
  ReactFlowProvider,
} from "reactflow";
import { Image, ListChecks, User } from "lucide-react";

import "reactflow/dist/style.css";

const MessageNode = ({ data }: NodeProps) => {
  return (
    <div
      className={`glass-panel px-4 py-3 max-w-xs ${data.accent || "bg-white"}`}
    >
      <div className="flex items-center gap-2 text-sm font-semibold">
        <User size={16} />
        <span className="uppercase tracking-wide">{data.role}</span>
      </div>
      <p className="mt-2 text-sm leading-relaxed whitespace-pre-line">
        {data.content}
      </p>
    </div>
  );
};

const PlanNode = ({ data }: NodeProps) => {
  const { step, idx } = data;
  return (
    <div className="glass-panel bg-white/80 dark:bg-slate-800/70 p-4 w-72">
      <div className="flex items-center gap-2 text-indigo-500 dark:text-indigo-300">
        <ListChecks size={16} />
        <span className="text-xs uppercase tracking-wide">Plan #{idx + 1}</span>
      </div>
      <div className="mt-2 text-base font-semibold text-slate-800 dark:text-slate-100">
        {step.task}
      </div>
      <p className="mt-1 text-sm text-slate-600 dark:text-slate-300">
        {step.description}
      </p>
      {step.options?.length ? (
        <div className="mt-3 flex flex-wrap gap-2">
          {step.options.map((opt: string) => (
            <span
              key={opt}
              className="text-xs px-2 py-1 rounded-full bg-indigo-100 text-indigo-700 dark:bg-indigo-900/60 dark:text-indigo-100"
            >
              {opt}
            </span>
          ))}
        </div>
      ) : null}
    </div>
  );
};

const ArtifactNode = ({ data }: NodeProps) => {
  return (
    <div className="glass-panel overflow-hidden bg-white/90 dark:bg-slate-800/70 w-[380px]">
      <div className="flex items-center gap-2 px-4 py-3 text-rose-500 dark:text-rose-200">
        <Image size={16} />
        <span className="text-xs uppercase tracking-wide">Artifact</span>
      </div>
      <div className="h-[220px] bg-slate-100 dark:bg-slate-900">
        <img src={data.url} alt="artifact" className="w-full h-full object-cover" />
      </div>
    </div>
  );
};

const nodeTypes = {
  message: MessageNode,
  plan: PlanNode,
  artifact: ArtifactNode,
};

export function FlowCanvas({ nodes, edges }: { nodes: Node[]; edges: Edge[] }) {
  return (
    <ReactFlowProvider>
      <div className="h-screen w-full">
        <ReactFlow
          nodes={nodes}
          edges={edges}
          nodeTypes={nodeTypes}
          defaultViewport={{ x: 0, y: 0, zoom: 0.8 }}
          fitView
          panOnScroll
          selectionOnDrag={false}
          proOptions={{ hideAttribution: true }}
        >
          <Background color="rgba(148,163,184,0.5)" gap={18} size={1} variant="dots" />
          <MiniMap zoomable pannable />
          <Controls showInteractive={false} />
        </ReactFlow>
      </div>
    </ReactFlowProvider>
  );
}
