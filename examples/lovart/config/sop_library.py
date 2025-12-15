"""Slot library for Lovart SOP collection flows."""

from __future__ import annotations

from dataclasses import dataclass
from typing import List


@dataclass
class Slot:
    """Represents a single slot to be collected for a project."""

    name: str
    question: str
    auto_fill_hint: str


@dataclass
class SopConfig:
    """Configuration describing slots for a given intent."""

    intent: str
    required_slots: List[Slot]


VI_DESIGN_SLOTS = SopConfig(
    intent="vi_design",
    required_slots=[
        Slot(
            name="brand_name",
            question="品牌名称是？（例如：Lovart Studio）",
            auto_fill_hint="Look for explicit brand mentions in the conversation or filenames.",
        ),
        Slot(
            name="style_reference",
            question="有参考风格或示例图吗？如果没有，可以描述偏好的风格。",
            auto_fill_hint="If an image is provided, run vision analysis to infer style cues.",
        ),
        Slot(
            name="color_palette",
            question="是否有品牌主色/辅色要求？",
            auto_fill_hint="Search for color hints (hex codes or color words) in previous turns.",
        ),
        Slot(
            name="deliverables",
            question="需要交付哪些物料？（如Logo、名片、社媒模板等）",
            auto_fill_hint="Default to a small branded kit when unspecified.",
        ),
    ],
)


SOP_LIBRARY = {
    VI_DESIGN_SLOTS.intent: VI_DESIGN_SLOTS,
}
