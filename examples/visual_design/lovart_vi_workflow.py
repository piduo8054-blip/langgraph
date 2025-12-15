"""LangGraph workflow that emulates the Lovart VI Visual Design Agent.

This example demonstrates how to orchestrate a multi-agent workflow with
LangGraph to generate visual identity design strategies and a structured
execution plan based on ambiguous user needs.
"""
from __future__ import annotations

import os
from typing import Any, Dict, List, TypedDict

from langchain_core.messages import HumanMessage, SystemMessage
from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI
from langgraph.graph import END, StateGraph
from langgraph.types import Command
from pydantic import BaseModel, Field

try:  # Optional dependency for mocking LLM calls in environments without an API key.
    from langchain_community.chat_models.fake import FakeListChatModel
except ImportError:  # pragma: no cover - dependency is optional for the example.
    FakeListChatModel = None

try:  # Optional dependency for Tavily image search.
    from tavily import TavilyClient
except ImportError:  # pragma: no cover - dependency is optional for the example.
    TavilyClient = None


# ---------------------------
# State schema
# ---------------------------
class AgentState(TypedDict):
    """Shared state across nodes in the VI design workflow."""

    user_request: str
    search_queries: List[str]
    inspiration_images: List[str]
    visual_analysis_report: str
    design_strategies: List[Dict[str, Any]]
    selected_strategy: Dict[str, Any]
    vi_execution_plan: Dict[str, Any]


# ---------------------------
# Pydantic models for structure
# ---------------------------
class SearchQueries(BaseModel):
    queries: List[str] = Field(..., min_items=3, max_items=6)


class DesignStrategy(BaseModel):
    name: str
    color_palette: List[str] = Field(..., description="Hex color codes")
    typography: str
    application: str = Field(..., description="Where and how to apply")
    hero_elements: List[str] = Field(..., description="Key motifs or textures")


class DesignStrategyList(BaseModel):
    strategies: List[DesignStrategy] = Field(..., min_items=3, max_items=4)


class ExecutionTask(BaseModel):
    task_type: str
    instruction: str
    details: List[str] | None = None


class ExecutionPlan(BaseModel):
    logo: ExecutionTask
    color_system: ExecutionTask
    signage: ExecutionTask
    apparel_and_merch: ExecutionTask
    spatial_touchpoints: ExecutionTask


# ---------------------------
# Utility helpers
# ---------------------------
MOCK_IMAGES = [
    "https://images.unsplash.com/photo-1521572267360-ee0c2909d518",
    "https://images.unsplash.com/photo-1523362628745-0c100150b504",
    "https://images.unsplash.com/photo-1521572163474-6864f9cf17ab",
    "https://images.unsplash.com/photo-1450107579227-4b9ff03cfd9d",
    "https://images.unsplash.com/photo-1437915015400-137312b61975",
    "https://images.unsplash.com/photo-1524666643752-b381eb00eff3",
]


def build_language_model(model: str = "gpt-4o", temperature: float = 0.2):
    """Return a chat model; fall back to a fake model if no API key is set."""

    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key and FakeListChatModel is not None:
        fake_responses = [
            '{"queries": ["American vintage barber interior", "retro barbershop signage", "aged brass typography barber"]}',
            "Aged brass, oxidized copper, deep teal and warm orange accents. Bold condensed sans-serif with beveled edges. Key elements: barber poles, motorcycles, distressed metal and mid-century wood grains.",
            '{"strategies": [ {"name": "方案 A - 经典复古力量型", "color_palette": ["#0F4C5C", "#F25C05", "#C7A17A"], "typography": "粗犷无衬线+压印效果", "application": "店面主视觉、社交媒体头图、名片", "hero_elements": ["机车、做旧金属、工业灯具"]}, {"name": "方案 B - 艺术拾荒者风格", "color_palette": ["#B7410E", "#D4AF37", "#F2E8CF"], "typography": "手写涂鸦字体搭配衬线标题", "application": "墙面壁画、印刷海报、围裙", "hero_elements": ["红砖、黄铜管、复古工具"]}, {"name": "方案 C - 柔和美式怀旧", "color_palette": ["#184E77", "#FFD166", "#E9C46A"], "typography": "圆角无衬线 + 复古手写体", "application": "灯箱、纸袋、价格牌", "hero_elements": ["霓虹灯框、油脂质感、木纹"]} ]}',
            '{"logo": {"task_type": "TEXT_TO_IMAGE", "instruction": "Vintage barber crest with motorcycle silhouette, embossed brass effect, deep teal and orange highlights", "details": null}, "color_system": {"task_type": "COLOR_PALETTE", "instruction": "Primary palette from方案 A", "details": ["#0F4C5C", "#F25C05", "#C7A17A"]}, "signage": {"task_type": "REFERENCE_TO_IMAGE", "instruction": "Use Ref_image_1 distressed metal texture with方案 A palette for outdoor signage", "details": null}, "apparel_and_merch": {"task_type": "TEXT_TO_IMAGE", "instruction": "Aprons and tees using oxidized copper print, include condensed sans lettering", "details": null}, "spatial_touchpoints": {"task_type": "REFERENCE_TO_IMAGE", "instruction": "Integrate mid-century wood grain from Ref_image_2 into waiting area panels", "details": null}}',
        ]
        return FakeListChatModel(responses=fake_responses)
    return ChatOpenAI(model=model, temperature=temperature)


def search_reference_images(query: str, max_results: int = 6) -> List[str]:
    """Search reference images with Tavily, falling back to mock URLs."""

    if TavilyClient is None:
        return MOCK_IMAGES[:max_results]

    api_key = os.getenv("TAVILY_API_KEY")
    if not api_key:
        return MOCK_IMAGES[:max_results]

    client = TavilyClient(api_key=api_key)
    results = client.search(query, search_depth="basic", max_results=max_results, include_images=True)
    images = results.get("images") or []
    if images:
        return images[:max_results]
    return MOCK_IMAGES[:max_results]


# ---------------------------
# Node implementations
# ---------------------------
def inspiration_search_node(state: AgentState, llm: ChatOpenAI):
    prompt = ChatPromptTemplate.from_messages(
        [
            SystemMessage(
                content=(
                    "你是资深视觉设计研究员。请将用户需求拆解成视觉搜索关键词，"
                    "聚焦风格、材质和场景词。每个关键词短语需便于图像搜索引擎理解。"
                )
            ),
            HumanMessage(
                content=(
                    "用户需求: {user_request}\n"
                    "返回3-6组英文搜索短语，符合视觉参考搜图习惯。"
                )
            ),
        ]
    )
    structured_llm = llm.with_structured_output(SearchQueries)
    response = structured_llm.invoke({"user_request": state["user_request"]})
    queries = response.queries
    images: List[str] = []
    for query in queries:
        images.extend(search_reference_images(query, max_results=2))
    return {"search_queries": queries, "inspiration_images": images[:8]}


def visual_perception_node(state: AgentState, llm: ChatOpenAI):
    template = ChatPromptTemplate.from_messages(
        [
            SystemMessage(
                content=(
                    "你是艺术总监，使用多模态视觉理解能力。分析参考图的配色方案(含Hex)、"
                    "字体风格、核心视觉元素以及材质质感。返回简洁的总结段落。"
                )
            ),
            HumanMessage(
                content=(
                    "原始需求: {user_request}\n"
                    "参考图 URL 列表:\n{image_list}\n"
                    "请重点标注颜色组合、字体类型、核心元素(如机车、做旧金属)及材质描述。"
                )
            ),
        ]
    )
    image_list = "\n".join(state.get("inspiration_images", []))
    messages = template.format_messages(user_request=state["user_request"], image_list=image_list)
    response = llm.invoke(messages)
    return {"visual_analysis_report": response.content}


def strategy_generation_node(state: AgentState, llm: ChatOpenAI):
    prompt = ChatPromptTemplate.from_messages(
        [
            SystemMessage(
                content=(
                    "作为创意策略总监，基于视觉分析报告输出3-4个差异化设计概念。"
                    "不要直接生成图片，而是生成‘设计概念’。每个方案需包含: 方案名称、"
                    "配色组合(HEX)、字体建议、应用场景描述以及核心元素。"
                )
            ),
            HumanMessage(
                content=(
                    "视觉分析:\n{analysis}\n"
                    "示例: 方案 A - 经典复古力量型（深青色+橙色，粗犷无衬线字体）；"
                    "方案 B - 艺术拾荒者风格（红砖色+黄铜，手写涂鸦字体）。"
                )
            ),
        ]
    )
    structured_llm = llm.with_structured_output(DesignStrategyList)
    result = structured_llm.invoke({"analysis": state["visual_analysis_report"]})
    return {"design_strategies": [s.model_dump() for s in result.strategies]}


def human_feedback_node(state: AgentState, *, selected_strategy: Dict[str, Any] | None = None):
    """Placeholder node waiting for human selection, populated via interrupt resume."""

    if selected_strategy:
        return {"selected_strategy": selected_strategy}

    strategies = state.get("design_strategies", [])
    chosen = strategies[0] if strategies else {}
    return {"selected_strategy": chosen}


def vi_execution_planning_node(state: AgentState, llm: ChatOpenAI):
    prompt = ChatPromptTemplate.from_messages(
        [
            SystemMessage(
                content=(
                    "你是一个 VI 系统执行官。基于用户选择的方案，生成具体落地任务清单。"
                    "每个任务需明确引用参考图（如 Ref_image_1 的做旧金属质感），"
                    "并输出适合 Midjourney 或 SD 的详细提示词。"
                )
            ),
            HumanMessage(
                content=(
                    "用户需求: {user_request}\n"
                    "已选策略: {strategy}\n"
                    "参考图列表:\n{image_list}\n"
                    "按以下结构生成 JSON: Logo设计、色彩系统、主招牌、工作服/周边、空间触点。"
                )
            ),
        ]
    )
    structured_llm = llm.with_structured_output(ExecutionPlan)
    message = prompt.format_messages(
        user_request=state["user_request"],
        strategy=state["selected_strategy"],
        image_list="\n".join(state.get("inspiration_images", [])),
    )
    plan = structured_llm.invoke(message)
    return {"vi_execution_plan": plan.model_dump()}


# ---------------------------
# Graph assembly
# ---------------------------
def build_vi_graph(text_llm: ChatOpenAI, vision_llm: ChatOpenAI):
    graph = StateGraph(AgentState)

    graph.add_node("inspiration_search_node", lambda state: inspiration_search_node(state, text_llm))
    graph.add_node("visual_perception_node", lambda state: visual_perception_node(state, vision_llm))
    graph.add_node("strategy_generation_node", lambda state: strategy_generation_node(state, text_llm))
    graph.add_node("human_feedback_node", human_feedback_node)
    graph.add_node("vi_execution_planning_node", lambda state: vi_execution_planning_node(state, text_llm))

    graph.set_entry_point("inspiration_search_node")
    graph.add_edge("inspiration_search_node", "visual_perception_node")
    graph.add_edge("visual_perception_node", "strategy_generation_node")
    graph.add_edge("strategy_generation_node", "human_feedback_node")
    graph.add_edge("human_feedback_node", "vi_execution_planning_node")
    graph.add_edge("vi_execution_planning_node", END)

    return graph.compile(interrupt_before=["human_feedback_node"])


# ---------------------------
# Main simulation
# ---------------------------
def main():
    """Run a sample VI design workflow with a simulated user choice."""

    text_llm = build_language_model()
    vision_llm = build_language_model()
    app = build_vi_graph(text_llm, vision_llm)

    initial_state: AgentState = {
        "user_request": "美式复古理发店的视觉识别，突出机车与做旧金属质感",
        "search_queries": [],
        "inspiration_images": [],
        "visual_analysis_report": "",
        "design_strategies": [],
        "selected_strategy": {},
        "vi_execution_plan": {},
    }

    # First pass: run until the human feedback interrupt.
    try:
        result = app.invoke(initial_state)
    except Exception as exc:  # Handling interrupt raised by static breakpoint.
        interrupts = getattr(exc, "args", []) or []
        interrupt_value = interrupts[0].value if interrupts and hasattr(interrupts[0], "value") else {}
        strategies = interrupt_value.get("design_strategies") or []
        chosen_strategy = strategies[0] if strategies else {}

        resume_command = Command(resume={"human_feedback_node": {"selected_strategy": chosen_strategy}})
        result = app.invoke(resume_command)

    print("\n=== Final VI Execution Plan ===")
    print(result.get("vi_execution_plan"))


if __name__ == "__main__":
    main()
