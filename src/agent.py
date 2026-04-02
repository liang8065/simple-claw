"""
Agent Loop — the heart of Simple-Claw
Simplified from OpenClaw's pi-embedded-runner and tool execution pipeline.

Core loop (same as OpenClaw):
1. User sends message
2. Build system prompt + append to history
3. Send to LLM
4. If LLM returns tool calls → execute tools → feed results back → goto 3
5. If LLM returns text-only → deliver answer to user
6. Repeat until no tool calls or max iterations reached
"""
from __future__ import annotations

import json
from typing import List, Dict

from config import Config
from models import LLMProvider
from tools import ToolRegistry
from system_prompt import build_system_prompt, build_memory_prompt
from memory import MemoryManager


class Agent:
    """
    The core agent loop.
    """
    
    def __init__(self, config: Config = None):
        self.config = config or Config()
        self.llm = LLMProvider(self.config)
        self.tools = ToolRegistry(self.config)
        self.memory = MemoryManager(self.config)
        self.history: List[Dict] = []
        self.system_prompt = build_system_prompt(self.config)
        
        # Load memory context if available
        memory_prompt = build_memory_prompt(self.config)
        if memory_prompt:
            self.history = [
                {"role": "system", "content": self.system_prompt},
                {"role": "system", "content": "## Memory Context\n" + memory_prompt},
            ]
        else:
            self.history = [{"role": "system", "content": self.system_prompt}]
    
    def think(self, user_input: str) -> str:
        """
        Core agent loop — think, tool use, repeat.
        """
        self.history.append({"role": "user", "content": user_input})
        
        iteration = 0
        max_iter = self.config.max_tool_iterations
        
        while iteration < max_iter:
            iteration += 1
            response = self.llm.chat(self.history)
            tool_calls = self._parse_tool_calls(response)
            
            if not tool_calls:
                # Final answer
                self.memory.append_daily(
                    f"## User: {user_input[:100]}\n\n**Response:** {response[:500]}\n"
                )
                return response
            
            # Execute tool calls
            tool_results = []
            for tc in tool_calls:
                tool_id = tc["id"]
                tool_name = tc["name"]
                tool_args = tc["arguments"]
                result = self.tools.execute(tool_name, tool_args)
                tool_results.append({
                    "role": "user",
                    "content": f"Tool result for {tool_id} ({tool_name}):\n{result}"
                })
                self.history.append({
                    "role": "assistant",
                    "content": f'TOOL_CALL:{tool_id}:{tool_name}:{json.dumps(tool_args, ensure_ascii=False)}'
                })
            
            self.history.extend(tool_results)
            
            if len(self.history) > 100:
                return "[Safety] Too many tool iterations.\n\n" + response
        
        return "[Warning] Max tool iterations reached."
    
    def _parse_tool_calls(self, response: str) -> List[Dict]:
        """Parse tool calls from LLM response."""
        if not response.startswith("TOOL_CALL:"):
            return []
        
        tool_calls = []
        for line in response.split("\n"):
            if not line.startswith("TOOL_CALL:"):
                continue
            parts = line.split(":", 3)
            if len(parts) >= 4:
                try:
                    args = json.loads(parts[3])
                except json.JSONDecodeError:
                    args = {"_raw": parts[3]}
                tool_calls.append({
                    "id": parts[1],
                    "name": parts[2],
                    "arguments": args,
                })
        return tool_calls
    
    def reset(self):
        """Clear conversation history."""
        self.history = [{"role": "system", "content": self.system_prompt}]
        memory_prompt = build_memory_prompt(self.config)
        if memory_prompt:
            self.history.append({"role": "system", "content": "## Memory Context\n" + memory_prompt})
    
    def close(self):
        self.llm.close()
