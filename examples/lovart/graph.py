"""StateGraph wiring for the Lovart backend example."""

from __future__ import annotations

import pathlib
import sys

REPO_ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.extend(
    [
        str(REPO_ROOT / "libs" / "langgraph"),
        str(REPO_ROOT / "libs" / "checkpoint"),
    ]
)

from langgraph.checkpoint.memory import InMemorySaver
from langgraph.errors import GraphInterrupt
from langgraph.graph import END, START, StateGraph

from .nodes.chatbot import chatbot
from .nodes.collector import sop_collector
from .nodes.lumen import lumen_agent
from .nodes.router import coco_router
from .nodes.vi_agent import vi_executor, vi_planner
from .state import AgentState, RoutingTarget


def _router_edges(state: AgentState):
    decision = state.get("router_decision", {}) or {}
    target: RoutingTarget = decision.get("target", "end")  # type: ignore[assignment]
    mapping = {
        "chatbot": "chatbot",
        "lumen": "lumen",
        "collector": "collector",
        "end": END,
    }
    return mapping.get(target, END)


def _collector_edges(state: AgentState):
    if state.get("project_brief"):
        return "vi_planner"
    return "collector"


def build_lovart_graph():
    builder = StateGraph(AgentState)

    builder.add_node("router", coco_router)
    builder.add_node("chatbot", chatbot)
    builder.add_node("lumen", lumen_agent)
    builder.add_node("collector", sop_collector)
    builder.add_node("vi_planner", vi_planner)
    builder.add_node("vi_executor", vi_executor)

    builder.add_edge("vi_planner", "vi_executor")

    builder.add_conditional_edges("router", _router_edges)
    builder.add_conditional_edges("collector", _collector_edges)
    builder.add_edge("vi_executor", END)
    builder.add_edge(START, "router")

    return builder.compile(checkpointer=InMemorySaver())


def run_demo():
    """Run a happy-path demo to illustrate the flow."""

    graph = build_lovart_graph()
    state: AgentState = {
        "messages": [
            {
                "role": "user",
                "content": "请帮品牌 Lovart Studio 做一套 VI 设计，风格参考这张图。",
            }
        ],
        "uploads": ["minimalist-logo-board.png"],
    }
    return graph.invoke(state)


if __name__ == "__main__":
    try:
        final_state = run_demo()
    except GraphInterrupt as exc:  # pragma: no cover - demo helper
        print("Graph interrupted, awaiting user input:")
        print(exc)
    else:
        for m in final_state.get("messages", []):
            print(f"[{m['role']}] {m['content']}")
        if final_state.get("generated_assets"):
            print("Assets:", final_state["generated_assets"])
