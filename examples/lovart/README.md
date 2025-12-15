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

## HTTP server with CORS for the canvas UI
To expose the graph to a browser client with permissive CORS, run the FastAPI wrapper:

```
pip install "fastapi>=0.110" "uvicorn>=0.29"
uvicorn examples.lovart.api_server:app --reload --port 8000
```

This publishes `POST /api/lovart/chat` that appends a user message, executes the graph, and returns the updated `AgentState`. Interrupts are returned under the `interrupt` key so the UI can prompt for choices.

## Lovart-style canvas frontend (React + Vite)
The `examples/lovart/frontend` folder contains a Lovart-inspired, React Flow-powered canvas that maps backend data to nodes:

- **User/Agent nodes**: `messages` render as user/agent bubbles.
- **Plan nodes**: `vi_plan` entries render as linked cards.
- **Artifact nodes**: `generated_assets` render as large image tiles.
- Animated edges visualize the data flow; the canvas supports infinite pan/zoom with a dotted background.

### Initialize the project

```
cd examples/lovart/frontend
npm install
```

The install brings in the required stack: `react`, `react-dom`, `axios`, `reactflow`, `lucide-react`, `tailwindcss`, `postcss`, `autoprefixer`, `classnames`, `@vitejs/plugin-react`, and `typescript`.

### Configure the backend endpoint

Create a `.env` file (or export an environment variable) so the frontend can call the API server started above:

```
VITE_API_BASE_URL=http://localhost:8000
```

The FastAPI middleware already enables `Access-Control-Allow-Origin: *`, so a Vite dev server on `localhost:5173` can reach it without extra setup.

### Run the canvas UI

```
npm run dev
```

Then open the printed Vite URL (default `http://localhost:5173`). Use the floating chat panel to send instructions; plan steps, agent replies, and generated assets will stream onto the infinite canvas with animated edges and dark-mode styling.
