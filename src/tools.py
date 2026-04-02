"""
Tool System
Simplified from OpenClaw's tool system.
Provides: read, write, edit, exec, web_search, web_fetch
"""
from __future__ import annotations

import os
import re
import json
import subprocess
from pathlib import Path
from typing import List, Dict

import httpx
from config import Config


class ToolRegistry:
    """Registry of available tools."""
    
    def __init__(self, config: Config):
        self.config = config
        self.handlers = {
            "read": self.do_read,
            "write": self.do_write,
            "edit": self.do_edit,
            "exec": self.do_exec,
            "web_search": self.do_web_search,
            "web_fetch": self.do_web_fetch,
        }
    
    def execute(self, tool_name: str, args: Dict) -> str:
        handler = self.handlers.get(tool_name)
        if not handler:
            return f"[Error] Unknown tool: {tool_name}"
        try:
            return handler(**args)
        except Exception as e:
            return f"[Error] Tool '{tool_name}' failed: {type(e).__name__}: {e}"
    
    def do_read(self, path=None, file_path=None, offset=None, limit=None):
        fpath = path or file_path
        if not fpath:
            return "[Error] No path provided"
        p = Path(fpath)
        if not p.exists():
            return f"[Error] File not found: {fpath}"
        try:
            content = p.read_text(encoding="utf-8")
            if offset or limit:
                lines = content.split('\n')
                start = (offset or 1) - 1
                lines = lines[start:start + limit] if limit else lines[start:]
                content = '\n'.join(lines)
            if len(content) > 20000:
                return content[:20000] + f"\n\n[...truncated, {len(content)} total chars...]"
            return content
        except UnicodeDecodeError:
            return f"[Info] Binary file: {p.name} ({p.stat().st_size} bytes)"
    
    def do_write(self, path=None, file_path=None, content=""):
        fpath = path or file_path
        if not fpath:
            return "[Error] No path provided"
        p = Path(fpath)
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(content, encoding="utf-8")
        return f"Wrote {len(content)} bytes to {fpath}"
    
    def do_edit(self, path=None, file_path=None, old_string=None, oldText=None, new_string=None, newText=None):
        fpath = path or file_path
        if not fpath:
            return "[Error] No path provided"
        old = old_string or oldText
        new = new_string or newText
        if old is None:
            return "[Error] No old_string provided"
        p = Path(fpath)
        if not p.exists():
            return f"[Error] File not found: {fpath}"
        content = p.read_text(encoding="utf-8")
        if old not in content:
            return f"[Error] Text not found in file. Preview:\n{content[:100]}..."
        content = content.replace(old, new, 1)
        p.write_text(content, encoding="utf-8")
        return f"Edited {fpath}"
    
    def do_exec(self, command, workdir=None, timeout=30):
        if not command:
            return "[Error] No command provided"
        cwd = workdir or str(Path.cwd())
        try:
            result = subprocess.run(
                command, shell=True, capture_output=True, text=True,
                timeout=timeout, cwd=cwd,
            )
            output = ""
            if result.stdout:
                output += result.stdout.rstrip()
            if result.stderr and result.returncode != 0:
                output += ("\n" if output else "") + f"[stderr] {result.stderr.rstrip()}"
            if result.returncode != 0 and not output:
                output = f"[Exit code: {result.returncode}]"
            if len(output) > 20000:
                output = output[:20000] + "\n\n[...truncated...]"
            return output or "(empty output)"
        except subprocess.TimeoutExpired:
            return f"[Error] Timed out after {timeout}s"
        except Exception as e:
            return f"[Error] {e}"
    
    def do_web_search(self, query, count=5):
        brave_key = os.environ.get("BRAVE_API_KEY", "")
        if brave_key:
            try:
                resp = httpx.get(
                    "https://api.search.brave.com/res/v1/web/search",
                    headers={"X-Subscription-Token": brave_key},
                    params={"q": query, "count": min(count, 10)},
                    timeout=15,
                )
                resp.raise_for_status()
                data = resp.json()
                results = data.get("web", {}).get("results", [])
                if results:
                    parts = []
                    for r in results[:count]:
                        parts.append(f"- **{r.get('title', '')}**: {r.get('url', '')}\n  {r.get('description', '')[:200]}")
                    return "\n".join(parts)
                return "No results found"
            except Exception as e:
                return f"[Search failed: {e}]"
        return f"[Note] No BRAVE_API_KEY. Searched for: {query}"
    
    def do_web_fetch(self, url, max_chars=5000):
        if not url:
            return "[Error] No URL provided"
        try:
            resp = httpx.get(url, follow_redirects=True, timeout=30)
            resp.raise_for_status()
            html = resp.text
            html = re.sub(r'<script[^>]*>.*?</script>', '', html, flags=re.DOTALL)
            html = re.sub(r'<style[^>]*>.*?</style>', '', html, flags=re.DOTALL)
            html = re.sub(r'<h([1-6])[^>]*>(.*?)</h\1>', lambda m: '#' * int(m.group(1)) + ' ' + m.group(2) + '\n', html, flags=re.DOTALL)
            html = re.sub(r'<a[^>]*href="([^"]*)"[^>]*>(.*?)</a>', lambda m: f'[{m.group(2)}]({m.group(1)})', html, flags=re.DOTALL)
            html = re.sub(r'<br\s*/?>', '\n', html)
            html = re.sub(r'<p[^>]*>(.*?)</p>', r'\1\n\n', html, flags=re.DOTALL)
            text = re.sub(r'<[^>]+>', ' ', html)
            text = re.sub(r'\s+', ' ', text).strip()
            if len(text) > max_chars:
                return text[:max_chars] + f"\n\n[...truncated ({len(text)} total chars)...]"
            return text
        except Exception as e:
            return f"[Error] {e}"
    
    def tool_list(self):
        return [
            {"name": "read", "description": "Read file contents"},
            {"name": "write", "description": "Create or overwrite a file"},
            {"name": "edit", "description": "Make surgical edits to a file"},
            {"name": "exec", "description": "Execute shell commands"},
            {"name": "web_search", "description": "Search the web"},
            {"name": "web_fetch", "description": "Fetch content from a URL"},
        ]
