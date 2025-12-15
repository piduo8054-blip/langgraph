"""ChatBot node that uses mock RAG to answer general questions."""

from __future__ import annotations

from ..config.rag_mock import KNOWLEDGE_SNIPPETS
from ..state import AgentState


def chatbot(state: AgentState) -> AgentState:
    question = state.get("messages", [])[-1]["content"] if state.get("messages") else ""

    matched = [
        snippet
        for snippet in KNOWLEDGE_SNIPPETS
        if any(word.lower() in snippet.lower() for word in ["lovart", "agent", "router", "vi"])
    ]
    matched = matched or KNOWLEDGE_SNIPPETS[:2]

    answer = (
        "\n".join(matched)
        + "\n\n"
        + f"针对你的问题（{question}），以上是 Lovart 知识库的关键摘要。"
    )

    return {
        "knowledge_context": matched,
        "messages": [
            {
                "role": "chatbot",
                "content": answer,
            }
        ],
    }
