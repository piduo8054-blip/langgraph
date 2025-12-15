"""Simple design pipeline implemented by the Lumen agent."""

from __future__ import annotations

from typing import Dict, List

from ..state import AgentState
from ..tools import mock_image_gen, mock_vision_analysis


def _optimize_prompt(user_prompt: str, vision_notes: Dict[str, str] | None) -> str:
    extras = []
    if vision_notes:
        extras.extend(vision_notes.values())
    extras.append("cinematic lighting, 4k render")
    return f"{user_prompt} | " + " | ".join(extras)


def lumen_agent(state: AgentState) -> AgentState:
    user_prompt = state.get("messages", [])[-1]["content"] if state.get("messages") else ""

    vision_notes: Dict[str, str] | None = None
    uploads: List[str] = state.get("uploads", []) or []
    if uploads:
        vision_notes = mock_vision_analysis(uploads[0])

    optimized = _optimize_prompt(user_prompt, vision_notes)
    asset_url = mock_image_gen(optimized)

    message_lines = ["Lumen 已生成图片：", asset_url]
    if vision_notes:
        message_lines.append(f"参考图分析: {vision_notes}")

    return {
        "generated_assets": [asset_url],
        "messages": [{"role": "lumen", "content": "\n".join(message_lines)}],
    }
