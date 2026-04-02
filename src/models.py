"""
LLM Provider -- OpenAI-compatible API
Simplified from OpenClaw's src/agents/models-config.ts
"""
from __future__ import annotations

import json
from typing import List, Dict

import httpx
from config import Config


class LLMProvider:
    """OpenAI-compatible LLM provider (supports DashScope, OpenRouter, etc.)"""
    
    def __init__(self, config: Config):
        self.config = config
        self.client = httpx.Client(
            base_url=config.base_url,
            headers={
                "Authorization": "Bearer " + config.api_key,
                "Content-Type": "application/json",
            },
            timeout=120,
        )
    
    def chat(self, messages: List[Dict[str, str]]) -> str:
        payload = {
            "model": self.config.model,
            "messages": messages,
            "max_tokens": self.config.max_tokens,
            "temperature": self.config.temperature,
        }
        
        try:
            response = self.client.post("/v1/chat/completions", json=payload)
            response.raise_for_status()
            data = response.json()
            
            if "choices" in data and data["choices"]:
                message = data["choices"][0].get("message", {})
                content = message.get("content", "")
                
                if message.get("tool_calls"):
                    return self._format_tool_calls(message["tool_calls"])
                
                return content or "(empty response)"
            
            return "[Unexpected response format]"
            
        except httpx.TimeoutException:
            return "[Error] Request timed out"
        except httpx.HTTPStatusError as e:
            return f"[API Error] {e.response.status_code}: {e.response.text[:200]}"
        except Exception as e:
            return f"[Error] {str(e)}"
    
    def _format_tool_calls(self, tool_calls: list) -> str:
        parts = []
        for tc in tool_calls:
            tool_name = tc.get("function", {}).get("name", "unknown")
            tool_args_str = tc.get("function", {}).get("arguments", "{}")
            try:
                tool_args = json.loads(tool_args_str)
            except json.JSONDecodeError:
                tool_args = {"_raw": tool_args_str}
            tool_id = tc.get("id", "unknown_id")
            parts.append(
                "TOOL_CALL:{}:{}:{}".format(
                    tool_id, tool_name, json.dumps(tool_args, ensure_ascii=False)
                )
            )
        return "\n".join(parts)
    
    def close(self):
        self.client.close()
