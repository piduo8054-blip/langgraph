# Lovart Multi-Agent Backend (LangGraph Demo)

This example implements the "Lovart" backend with a routing gateway and layered agents driven by **StateGraph**. The graph wires five core nodes:

- **Coco Router**: entrypoint, intent recognition, guardrails, and SOP config handoff.
- **ChatBot**: RAG-like responder for Lovart FAQs using mock snippets.
- **Lumen Agent**: lightweight single-image pipeline with optional vision analysis and prompt optimization.
- **SOP Collector**: ReAct-style requirements cleaner that auto-fills slots with history, vision, and search tools before asking follow-ups.
- **VI Agent**: plan-and-execute expert; planner writes to the shared `vi_plan` field, and the executor supports human-in-the-loop with interrupts.

## File structure
```
examples/lovart/
├── README.md
├── config/
│   ├── rag_mock.py          # Mock KB snippets for ChatBot
│   └── sop_library.py       # Slot definitions for VI design SOP
├── graph.py                 # StateGraph wiring + demo runner
├── nodes/
│   ├── chatbot.py           # Node B implementation
│   ├── collector.py         # Node D (SOP Collector)
│   ├── lumen.py             # Node C (Lumen agent)
│   ├── router.py            # Node A (Coco Router)
│   └── vi_agent.py          # Node E (VI planner + executor)
├── state.py                 # Shared AgentState + reducers
└── tools.py                 # Mock tavily / vision / image generation tools
```

## Run the demo
```
python -m examples.lovart.graph
```
Make sure the LangGraph packages are available locally, for example via `pip install -e libs/langgraph libs/checkpoint` from the repo root.
This seeds a VI design request with an uploaded reference, showing routing -> slot filling -> planning. The VI executor will raise an interrupt when it reaches the style-selection step to model human approval.
