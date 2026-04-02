# 🦀 Simple-Claw

> A minimal OpenClaw implementation — distilled to its essence.

## What is this?

A simplified version of [OpenClaw](https://github.com/openclaw/openclaw) that captures the core architecture: **agent loop + tool calling + workspace context + memory**. No gateway, no channels — just a clean CLI interface.

## What's included

| OpenClaw Feature | Simple-Claw Implementation |
|---|---|
| Gateway (HTTP + WS) | ❌ Removed — CLI only |
| Agent Loop (tool-use) | ✅ Full agentic loop with tool execution |
| Tool System | ✅ read, write, edit, exec, web_fetch, web_search |
| Workspace Context | ✅ AGENTS.md, SOUL.md, USER.md, IDENTITY.md |
| Memory System | ✅ MEMORY.md + daily notes (memory/YYYY-MM-DD.md) |
| Multiple Channels | ❌ CLI only |
| Sub-agents | ❌ Not included |
| Skills System | ✅ Basic skill file discovery |
| Model Provider | ✅ DashScope (Qwen) via httpx |
| Session History | ✅ In-memory conversation history per session |
| System Prompt Builder | ✅ From workspace files |

## Quick Start

```bash
# Install dependencies
uv sync

# Set your API key
export DASHSCOPE_API_KEY="your-key-here"

# Run
uv run python src/main.py
```

## Architecture

```
main.py (CLI entry)
├── config.py          — API key, model, workspace settings
├── system_prompt.py   — Build system prompt from workspace files (like OpenClaw's system-prompt.ts)
├── models.py          — LLM provider abstraction (OpenAI-compatible API)
├── tools.py           — Tool definitions and execution
├── agent.py           — Core agent loop (like OpenClaw's pi-embedded-runner)
└── memory.py          — Memory management (MEMORY.md, daily notes)
```

## Comparison with OpenClaw

OpenClaw is ~70,000 lines of TypeScript. Simple-Claw is ~800 lines of Python.

The core concept is identical:
1. Build system prompt from workspace context
2. Send user message with history to LLM
3. Execute tool calls returned by LLM
4. Feed results back, repeat until no tools
5. Return final answer

## Files structure

```
simple-claw/
├── pyproject.toml
├── README.md
├── src/
│   ├── __init__.py
│   ├── main.py          # Entry point
│   ├── config.py        # Configuration
│   ├── system_prompt.py # System prompt builder
│   ├── models.py        # LLM provider
│   ├── tools.py         # Tool definitions
│   ├── agent.py         # Agent loop
│   └── memory.py        # Memory system
└── workspace/
    └── memory/          # Daily memory notes
```

## License

MIT — same as OpenClaw
