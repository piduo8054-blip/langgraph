"""Router node responsible for intent detection and guardrails."""

from __future__ import annotations

import re
from typing import Dict

from ..config.sop_library import VI_DESIGN_SLOTS
from ..state import AgentState, RoutingTarget


def _has_violence(text: str) -> bool:
    banned = ["weapon", "terror", "hate"]
    lowered = text.lower()
    return any(term in lowered for term in banned)


def _requires_video_limit(text: str) -> bool:
    return bool(re.search(r"(10\s*videos|ten\s*videos)", text, flags=re.IGNORECASE))


def _guess_intent(text: str) -> RoutingTarget:
    lowered = text.lower()
    if any(keyword in lowered for keyword in ["vi设计", "visual identity", "brand system", "vi design"]):
        return "collector"
    if any(keyword in lowered for keyword in ["画", "生成", "logo", "illustration", "image"]):
        return "lumen"
    return "chatbot"


def coco_router(state: AgentState) -> AgentState:
    """Main gateway node for Lovart."""

    last_user = state.get("messages", [])[-1]["content"] if state.get("messages") else ""

    if _requires_video_limit(last_user):
        denial = "抱歉，单次请求最多处理 10 个视频，请减少数量后再试。"
        return {
            "messages": [{"role": "router", "content": denial}],
            "router_decision": {"target": "end", "reason": "video_limit"},
        }

    if _has_violence(last_user):
        return {
            "messages": [
                {"role": "router", "content": "请求包含违规内容，已终止。"},
            ],
            "router_decision": {"target": "end", "reason": "safety"},
        }

    target = _guess_intent(last_user)
    intent: str | None = None
    decision: Dict[str, str] = {"target": target}

    if target == "collector":
        intent = VI_DESIGN_SLOTS.intent
        decision.update({"sop_intent": intent, "reason": "complex_vi"})
    elif target == "lumen":
        intent = "simple_design"
        decision.update({"reason": "single_image"})
    else:
        intent = "chat"
        decision.update({"reason": "general_question"})

    notes = [
        "Coco Router 完成意图识别: {intent}",
        "目标节点: {target}",
    ]

    if intent == VI_DESIGN_SLOTS.intent:
        notes.append("已加载 VI 设计 SOP 配置，共需填充 %s 个槽位。" % len(VI_DESIGN_SLOTS.required_slots))

    return {
        "messages": [
            {
                "role": "router",
                "content": " | ".join(note.format(intent=intent, target=target) for note in notes),
            }
        ],
        "user_intent": intent,
        "router_decision": decision,
    }
