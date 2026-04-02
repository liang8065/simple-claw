"""
Memory System
Simplified from OpenClaw's src/agents/memory-search.ts and memory management.
"""
from pathlib import Path
from datetime import datetime
from config import Config


class MemoryManager:
    """Manages long-term and daily memory (like OpenClaw's MEMORY.md + daily notes)."""
    
    def __init__(self, config: Config):
        self.config = config
    
    def append_daily(self, text: str):
        """Append text to today's daily memory file."""
        today = datetime.now().strftime("%Y-%m-%d")
        df = self.config.memory_dir / f"{today}.md"
        
        header = f"# {today} Daily Notes\n\n"
        if df.exists():
            existing = df.read_text(encoding="utf-8")
            if header.strip() not in existing:
                # Prepend header if not already there
                df.write_text(header + existing + "\n\n" + text, encoding="utf-8")
            else:
                with df.open("a", encoding="utf-8") as f:
                    f.write("\n\n" + text)
        else:
            df.write_text(header + text, encoding="utf-8")
    
    def search(self, query: str, max_results: int = 5) -> list[str]:
        """Simple text search across memory files."""
        results = []
        query_lower = query.lower()
        
        # Search MEMORY.md
        mf = self.config.workspace_dir / self.config.memory_file
        if mf.exists():
            content = mf.read_text(encoding="utf-8")
            if query_lower in content.lower():
                results.append(f"[MEMORY.md] {self._extract_snippet(content, query)}")
        
        # Search daily files (most recent first)
        for df in sorted(self.config.memory_dir.glob("*.md"), reverse=True):
            if len(results) >= max_results:
                break
            content = df.read_text(encoding="utf-8")
            if query_lower in content.lower():
                results.append(f"[{df.name}] {self._extract_snippet(content, query)}")
        
        return results
    
    def _extract_snippet(self, text: str, query: str, context: int = 200) -> str:
        """Extract a snippet around a query match."""
        idx = text.lower().find(query.lower())
        if idx == -1:
            return text[:context] + "..."
        start = max(0, idx - context)
        end = min(len(text), idx + len(query) + context)
        snippet = text[start:end].replace("\n", " ")
        if start > 0:
            snippet = "..." + snippet
        if end < len(text):
            snippet = snippet + "..."
        return snippet
