"""State definitions for the Lovart multi-agent workflow."""

from __future__ import annotations

from typing import Annotated, Dict, List, Literal, Optional

from typing_extensions import TypedDict


def append_messages(left: Optional[List[Dict[str, str]]], right: List[Dict[str, str]]):
    left = left or []
    return left + right


def merge_plans(left: Optional[List[Dict]], right: List[Dict]):
    left = left or []
    return left + right


def append_list(left: Optional[List[str]], right: List[str]):
    left = left or []
    return left + right


class AgentState(TypedDict, total=False):
    messages: Annotated[List[Dict[str, str]], append_messages]
    user_intent: Optional[str]
    router_decision: Optional[Dict[str, str]]
    sop_data: Dict[str, str]
    project_brief: Optional[Dict[str, str]]
    vi_plan: Annotated[List[Dict], merge_plans]
    knowledge_context: Optional[List[str]]
    uploads: Annotated[List[str], append_list]
    generated_assets: Annotated[List[str], append_list]


RoutingTarget = Literal["chatbot", "lumen", "collector", "end"]
