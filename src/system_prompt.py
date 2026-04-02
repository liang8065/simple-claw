"""
System Prompt Builder
Simplified from OpenClaw's src/agents/system-prompt.ts
Builds the system prompt by loading workspace context files.
"""
from pathlib import Path
from config import Config
from datetime import datetime
import platform


def build_system_prompt(config: Config) -> str:
    """
    Build the system prompt from workspace context files.
    Mirrors OpenClaw's approach: load AGENTS.md, SOUL.md, USER.md, etc.
    and inject runtime info (date, tools, workspace).
    """
    parts = []
    
    # Core identity and instructions
    for fname in config.system_files:
        fpath = config.workspace_dir / fname
        if fpath.exists():
            try:
                content = fpath.read_text(encoding="utf-8")
                parts.append(f"## {fname}\n{content.strip()}")
            except Exception:
                pass
    
    # Runtime context (injected like OpenClaw's runtime sections)
    runtime_parts = []
    
    # Date & time
    runtime_parts.append(
        f"## Current Date & Time\n"
        f"Time zone: Asia/Shanghai\n"
        f"Current: {datetime.now().strftime('%Y-%m-%d %H:%M:%S %Z')}"
    )
    
    # System info
    runtime_parts.append(
        f"## Runtime Environment\n"
        f"Platform: {platform.system()} {platform.release()}\n"
        f"Python: {platform.python_version()}\n"
        f"Working directory: {Path.cwd()}\n"
        f"Workspace: {config.workspace_dir}"
    )
    
    # Available tools
    runtime_parts.append(
        "## Available Tools\n"
        "You have access to these tools:\n"
        "- `read`: Read file contents (text files and images)\n"
        "- `write`: Create or overwrite files\n"
        "- `edit`: Make precise edits to files\n"
        "- `exec`: Execute shell commands\n"
        "- `process`: Manage background exec sessions\n"
        "- `web_search`: Search the web\n"
        "- `web_fetch`: Fetch and extract readable content from a URL\n"
        "- `memory_search`: Search your memory\n"
    )
    
    # Response format instructions (inspired by OpenClaw's agent loop)
    runtime_parts.append(
        "## How to Respond\n"
        "1. Think through the problem step by step\n"
        "2. Use the tools available when you need to take actions\n"
        "3. Format tool requests using the XML-style function call format\n"
        "4. If you need to call a tool, output ONLY the tool call, then wait for results\n"
        "5. When you have enough information, give your final answer"
    )
    
    parts.append("\n\n".join(runtime_parts))
    
    return "\n\n".join(parts)


def build_memory_prompt(config: Config) -> str | None:
    """
    Load recent memory files to provide context.
    Mirrors OpenClaw's memory recall pattern.
    """
    today = datetime.now().strftime("%Y-%m-%d")
    memory_parts = []
    
    # Load MEMORY.md (long-term memory)
    mf = config.workspace_dir / config.memory_file
    if mf.exists():
        try:
            content = mf.read_text(encoding="utf-8")
            memory_parts.append(f"# MEMORY.md\n{content.strip()}")
        except Exception:
            pass
    
    # Load today's daily notes
    df = config.memory_dir / f"{today}.md"
    if df.exists():
        try:
            content = df.read_text(encoding="utf-8")
            memory_parts.append(f"# Today's Notes ({today})\n{content.strip()}")
        except Exception:
            pass
    
    return "\n\n".join(memory_parts) if memory_parts else None
