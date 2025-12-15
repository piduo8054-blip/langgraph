"""SOP collector that auto-fills slots with tool calls and follow-up questions."""

from __future__ import annotations

import re
from typing import Dict, List

from ..config.sop_library import SOP_LIBRARY
from ..state import AgentState
from ..tools import mock_vision_analysis, tavily_search


def _extract_brand_name(text: str) -> str | None:
    match = re.search(r"([A-Z][A-Za-z0-9]+(?:\s+[A-Z][A-Za-z0-9]+)?)", text)
    return match.group(0) if match else None


def _auto_fill_from_history(messages: List[Dict[str, str]], uploads: List[str]) -> Dict[str, str]:
    collected: Dict[str, str] = {}
    merged_content = " \n".join(msg["content"] for msg in messages)

    if brand := _extract_brand_name(merged_content):
        collected["brand_name"] = brand

    if "颜色" in merged_content or "color" in merged_content.lower():
        collected["color_palette"] = "从对话中捕获的颜色偏好：强调深蓝/玫红"

    if uploads:
        collected.update(mock_vision_analysis(uploads[0]))

    return collected


def _apply_tool_strategy(sop_data: Dict[str, str]) -> Dict[str, str]:
    updates: Dict[str, str] = {}

    if "style_reference" not in sop_data and sop_data.get("brand_name"):
        search_hits = tavily_search(f"{sop_data['brand_name']} visual identity")
        updates["style_reference"] = " | ".join(search_hits)

    if "deliverables" not in sop_data:
        updates["deliverables"] = "Logo + 名片 + PPT 封面 (默认物料包)"

    return updates


def sop_collector(state: AgentState) -> AgentState:
    decision = state.get("router_decision", {}) or {}
    sop_key = decision.get("sop_intent")
    sop_config = SOP_LIBRARY.get(sop_key)
    if not sop_config:
        return {"messages": [{"role": "collector", "content": "未找到匹配的 SOP 配置，结束。"}]}

    sop_data = dict(state.get("sop_data", {}))
    uploads = state.get("uploads", []) or []
    messages = state.get("messages", [])

    sop_data.update(_auto_fill_from_history(messages, uploads))
    sop_data.update(_apply_tool_strategy(sop_data))

    missing_questions = []
    for slot in sop_config.required_slots:
        if slot.name not in sop_data:
            missing_questions.append(slot.question)

    updates: AgentState = {"sop_data": sop_data}

    if missing_questions:
        prompt = "请补充以下信息以完善需求：\n- " + "\n- ".join(missing_questions)
        updates["messages"] = [{"role": "collector", "content": prompt}]
        return updates

    project_brief = {
        "intent": sop_config.intent,
        "slots": sop_data,
        "summary": f"品牌 {sop_data.get('brand_name', 'N/A')} 的 VI 设计需求已完成收集。",
    }

    updates.update(
        {
            "project_brief": project_brief,
            "messages": [
                {
                    "role": "collector",
                    "content": "槽位已填充完毕，生成 project_brief 并移交专家。",
                }
            ],
        }
    )
    return updates
