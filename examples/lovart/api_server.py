"""Simple FastAPI bridge for the Lovart StateGraph demo.

This HTTP layer exposes a chat-style endpoint that feeds user text and
optionally uploads into the Lovart backend graph, while enabling CORS so
a browser client can call it directly.
"""

from __future__ import annotations

from typing import Any, Dict, List, Optional

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from langgraph.errors import GraphInterrupt

from .graph import build_lovart_graph
from .state import AgentState

app = FastAPI(title="Lovart Backend API")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

_graph = build_lovart_graph()


class ChatRequest(BaseModel):
    message: str = Field(..., description="User utterance to append to the conversation")
    uploads: Optional[List[str]] = Field(
        default=None, description="Optional list of upload identifiers or URLs"
    )
    state: Optional[Dict[str, Any]] = Field(
        default=None, description="Existing AgentState payload to resume a run"
    )


@app.post("/api/lovart/chat")
def chat(req: ChatRequest):
    """Append a user message and execute the Lovart graph."""

    state: AgentState = {"messages": []}
    state.update(req.state or {})

    accumulated_uploads = list(state.get("uploads", []) or [])
    if req.uploads:
        accumulated_uploads.extend(req.uploads)

    updated_state: AgentState = {
        **state,
        "messages": (state.get("messages", []) or [])
        + [{"role": "user", "content": req.message}],
        "uploads": accumulated_uploads,
    }

    try:
        result = _graph.invoke(updated_state)
    except GraphInterrupt as exc:
        return {"state": updated_state, "interrupt": exc.payload}

    return {"state": result}


@app.get("/")
def root():
    return {"status": "ok", "detail": "Lovart backend is ready"}
