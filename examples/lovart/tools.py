"""Mock tools used across the Lovart agent network."""

from __future__ import annotations

import random
from typing import Dict, List


def tavily_search(query: str) -> List[str]:
    """Mock Tavily search tool used by SOP collection."""

    seed = random.Random(len(query))
    topics = [
        "brand positioning insight",
        "color palette inspiration",
        "style reference article",
        "competitive audit snippet",
    ]
    seed.shuffle(topics)
    return [f"{query}: {topic}" for topic in topics[:2]]


def mock_vision_analysis(image_hint: str) -> Dict[str, str]:
    """Return structured attributes extracted from a reference image."""

    return {
        "style_reference": f"解析到的风格: {image_hint} + minimal lines",
        "color_palette": "#0F172A / #E11D48 (from visual dominant colors)",
    }


def mock_image_gen(prompt: str) -> str:
    """Return a placeholder for generated image URL."""

    uid = abs(hash(prompt)) % 10_000
    return f"https://lovart.mock/assets/{uid}.png"
