import { useCallback, useEffect, useMemo, useState } from "react";
import type { Edge, Node } from "reactflow";
import { MarkerType } from "reactflow";

import { sendChat } from "../api/client";
import type { LovartState, PlanStep } from "../types";

const roleColors: Record<string, string> = {
  user: "bg-white text-slate-900 dark:bg-slate-800 dark:text-white",
  router: "bg-emerald-50 text-emerald-900 dark:bg-emerald-900/40 dark:text-emerald-50",
  collector: "bg-amber-50 text-amber-900 dark:bg-amber-900/40 dark:text-amber-50",
  vi_agent: "bg-indigo-50 text-indigo-900 dark:bg-indigo-900/40 dark:text-indigo-50",
  lumen: "bg-pink-50 text-pink-900 dark:bg-pink-900/40 dark:text-pink-50",
  chatbot: "bg-blue-50 text-blue-900 dark:bg-blue-900/40 dark:text-blue-50",
};

const fallbackState: LovartState = {
  messages: [
    { role: "user", content: "请帮 Lovart Studio 设计一套 VI 方案，风格参考上传图。" },
    { role: "router", content: "Coco Router 完成意图识别: vi_design | 目标节点: collector" },
    { role: "collector", content: "槽位已填充完毕，生成 project_brief 并移交专家。" },
    { role: "vi_agent", content: "VI Planner 已生成任务列表: search_style_refs, select_style, generate_logo_concepts" },
    { role: "vi_agent", content: "已检索 3 条风格参考并整理情绪板。\n生成初版 Logo 草图并导出 logo_concepts_v1.pdf。" },
  ],
  vi_plan: [
    {
      task: "search_style_refs",
      description: "Collect visual territory references for Lovart Studio.",
    },
    {
      task: "select_style",
      description: "Ask user to pick a preferred direction before深入设计",
      options: ["modern", "geometric", "handwritten"],
    },
    {
      task: "generate_logo_concepts",
      description: "Create initial logo explorations based on chosen style.",
    },
  ],
  generated_assets: [
    "https://images.unsplash.com/photo-1522199755839-a2bacb67c546?auto=format&fit=crop&w=900&q=80",
  ],
  user_intent: "vi_design",
};

function nodePositionForMessage(index: number, role: string) {
  const baseX = role === "user" ? -300 : role === "router" ? -50 : 200;
  return { x: baseX, y: index * 140 };
}

function buildPlanNodes(
  plan: PlanStep[],
  startY: number,
  attachFrom?: string,
): { nodes: Node[]; edges: Edge[] } {
  const nodes: Node[] = [];
  const edges: Edge[] = [];
  let prevId = attachFrom;

  plan.forEach((step, idx) => {
    const id = `plan-${idx}`;
    nodes.push({
      id,
      type: "plan",
      data: { step, idx },
      position: { x: 520, y: startY + idx * 180 },
    });

    if (prevId) {
      edges.push({
        id: `edge-${prevId}-${id}`,
        source: prevId,
        target: id,
        animated: true,
        markerEnd: { type: MarkerType.ArrowClosed },
      });
    }
    prevId = id;
  });

  return { nodes, edges };
}

function buildArtifactNodes(
  assets: string[],
  startY: number,
  attachFrom?: string,
): { nodes: Node[]; edges: Edge[] } {
  const nodes: Node[] = [];
  const edges: Edge[] = [];
  let prevId = attachFrom;

  assets.forEach((asset, idx) => {
    const id = `asset-${idx}`;
    nodes.push({
      id,
      type: "artifact",
      data: { url: asset },
      position: { x: 900, y: startY + idx * 220 },
    });

    if (prevId) {
      edges.push({
        id: `edge-${prevId}-${id}`,
        source: prevId,
        target: id,
        animated: true,
        markerEnd: { type: MarkerType.ArrowClosed },
      });
    }
    prevId = id;
  });

  return { nodes, edges };
}

function buildFlow(state: LovartState): { nodes: Node[]; edges: Edge[] } {
  const nodes: Node[] = [];
  const edges: Edge[] = [];

  const messages = state.messages || [];
  let lastMessageId: string | undefined;

  messages.forEach((msg, idx) => {
    const id = `msg-${idx}`;
    nodes.push({
      id,
      type: "message",
      data: { ...msg, accent: roleColors[msg.role] },
      position: nodePositionForMessage(idx, msg.role),
    });

    if (lastMessageId) {
      edges.push({
        id: `edge-${lastMessageId}-${id}`,
        source: lastMessageId,
        target: id,
        animated: true,
        markerEnd: { type: MarkerType.ArrowClosed },
      });
    }
    lastMessageId = id;
  });

  const plan = state.vi_plan || [];
  if (plan.length) {
    const { nodes: planNodes, edges: planEdges } = buildPlanNodes(
      plan,
      messages.length * 140 + 40,
      lastMessageId,
    );
    nodes.push(...planNodes);
    edges.push(...planEdges);
    lastMessageId = planNodes[planNodes.length - 1]?.id || lastMessageId;
  }

  const assets = state.generated_assets || [];
  if (assets.length) {
    const { nodes: artifactNodes, edges: artifactEdges } = buildArtifactNodes(
      assets,
      (messages.length + plan.length) * 140 + 80,
      lastMessageId,
    );
    nodes.push(...artifactNodes);
    edges.push(...artifactEdges);
  }

  return { nodes, edges };
}

function deriveAgent(state: LovartState): string {
  const messages = state.messages || [];
  const lastAgent = [...messages]
    .reverse()
    .find((msg) => msg.role !== "user")?.role;
  return lastAgent ? lastAgent.toUpperCase() : "IDLE";
}

export function useLovartFlow() {
  const [lovartState, setLovartState] = useState<LovartState>(fallbackState);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const flow = useMemo(() => buildFlow(lovartState), [lovartState]);

  useEffect(() => {
    setError(null);
  }, [lovartState]);

  const submit = useCallback(
    async (message: string) => {
      setIsLoading(true);
      try {
        const response = await sendChat(message, [], lovartState);
        setLovartState(response.state);
      } catch (err) {
        setError("后端暂时不可用，已切换到本地演示数据。");
        setLovartState(fallbackState);
      } finally {
        setIsLoading(false);
      }
    },
    [lovartState],
  );

  return {
    nodes: flow.nodes,
    edges: flow.edges,
    chatLog: lovartState.messages || [],
    submit,
    isLoading,
    activeAgent: deriveAgent(lovartState),
    error,
  };
}
