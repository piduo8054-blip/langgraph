# How to set up LangGraph in an IDE

This guide shows how to create a local Python workspace for LangGraph and wire it up to popular IDEs. The steps work for VS Code, Cursor, and JetBrains IDEs; adapt the paths to your environment.

## Prerequisites

- Python 3.10 or later
- An IDE with Python support (VS Code + Python extension, Cursor, PyCharm, etc.)
- An API key for your chosen model provider (for the example below we use `OPENAI_API_KEY`)

## 1. Create a project folder and virtual environment

Create an empty folder for your LangGraph project and initialize an isolated Python environment. From a terminal inside the folder:

```bash
python -m venv .venv
source .venv/bin/activate  # On Windows use: .venv\\Scripts\\activate
python -m pip install --upgrade pip
```

## 2. Install LangGraph and the model client

Install LangGraph plus the model client you plan to call. The example below uses OpenAI, but you can swap in any other LangChain-compatible chat model (Anthropic, Azure OpenAI, etc.).

```bash
pip install "langgraph>=0.2.60" langchain-openai
```

If you also want the official CLI for running local servers and Studio, add:

```bash
pip install langgraph-cli
```

## 3. Store your API keys in an `.env` file

Create a `.env` file at the project root so the IDE can load credentials without hard-coding them in source control:

```bash
OPENAI_API_KEY=sk-...
LANGCHAIN_TRACING_V2=true  # optional: send traces to LangSmith
LANGCHAIN_PROJECT=langgraph-ide
```

Most IDEs will automatically respect this file when configured in the next step.

## 4. Point the IDE at your interpreter and env file

### VS Code / Cursor

1. Open the project folder.
2. Press `Ctrl/Cmd + Shift + P` → **Python: Select Interpreter** → pick `.venv/bin/python` (or `.venv\\Scripts\\python.exe` on Windows).
3. Add a minimal workspace config so VS Code loads the `.env` file for debugging and scripts. Save this to `.vscode/settings.json`:

```json
{
  "python.defaultInterpreterPath": ".venv/bin/python",
  "python.envFile": "${workspaceFolder}/.env"
}
```

### JetBrains (PyCharm / IntelliJ Ultimate)

1. Open **Settings → Project → Python Interpreter** and add `.venv` as the interpreter.
2. Under **Run/Debug Configurations**, add an environment file (or copy key/value pairs into **Environment variables**).

## 5. Create and run a smoke test

Add a `main.py` file to verify the installation. This uses the prebuilt ReAct agent and a simple tool:

```python
from typing import Literal

from langchain_openai import ChatOpenAI
from langgraph.prebuilt import create_react_agent
from langchain_core.tools import tool


@tool
def get_weather(city: Literal["nyc", "sf"]):
    """Return canned weather responses."""
    if city == "nyc":
        return "It might be cloudy in nyc"
    elif city == "sf":
        return "It's always sunny in sf"
    raise ValueError("Unknown city")


tools = [get_weather]
model = ChatOpenAI(model="gpt-4o-mini", temperature=0)
agent = create_react_agent(model, tools=tools)

result = agent.invoke({"messages": [("user", "what is the weather in sf?")]})
print(result["messages"][-1])
```

Run `main.py` from the IDE debugger or the integrated terminal (`python main.py`). If the script succeeds, your IDE is ready to develop LangGraph apps.

## 6. Optional: use LangGraph Studio locally

If you installed `langgraph-cli`, you can bring up the visual IDE for debugging and prompt iteration:

```bash
langgraph dev
```

This starts a local server and opens Studio at `http://localhost:2024`, letting you inspect state transitions, replay runs, and experiment with tools without leaving your IDE.
