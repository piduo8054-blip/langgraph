"""VI expert agent implementing planner and executor."""

from __future__ import annotations

from langgraph.types import interrupt

from ..state import AgentState


def vi_planner(state: AgentState) -> AgentState:
    brief = state.get("project_brief", {}) or {}
    brand = brief.get("slots", {}).get("brand_name", "该品牌")

    plan = [
        {
            "task": "search_style_refs",
            "description": f"Collect visual territory references for {brand}.",
        },
        {
            "task": "select_style",
            "description": "Ask user to pick a preferred direction before深入设计",
            "options": ["modern", "geometric", "handwritten"],
        },
        {
            "task": "generate_logo_concepts",
            "description": "Create initial logo explorations based on chosen style.",
        },
    ]

    return {
        "vi_plan": plan,
        "messages": [
            {
                "role": "vi_agent",
                "content": "VI Planner 已生成任务列表: " + ", ".join(p["task"] for p in plan),
            }
        ],
    }


def vi_executor(state: AgentState) -> AgentState:
    plan = state.get("vi_plan", []) or []
    if not plan:
        return {"messages": [{"role": "vi_agent", "content": "没有可执行的计划。"}]}

    log_lines = []
    assets = []
    for task in plan:
        if task.get("task") == "select_style":
            return {
                "messages": [
                    {
                        "role": "vi_agent",
                        "content": "需要用户选择风格: " + ", ".join(task.get("options", [])),
                    }
                ],
                "__interrupt__": (
                    interrupt(
                        {
                            "question": "请选择喜欢的视觉方向",
                            "options": task.get("options", []),
                        }
                    ),
                ),
            }

        if task.get("task") == "search_style_refs":
            log_lines.append("已检索 3 条风格参考并整理情绪板。")
        elif task.get("task") == "generate_logo_concepts":
            assets.append("logo_concepts_v1.pdf")
            log_lines.append("生成初版 Logo 草图并导出 logo_concepts_v1.pdf。")
        else:
            log_lines.append(f"完成任务 {task.get('task')}")

    updates: AgentState = {
        "messages": [{"role": "vi_agent", "content": "\n".join(log_lines)}]
    }
    if assets:
        updates["generated_assets"] = assets
    return updates
