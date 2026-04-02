"""
Configuration — simplified from OpenClaw's config/
"""
import os
from pathlib import Path
from dataclasses import dataclass, field


def _default_wd():
    return Path.home() / ".openclaw" / "workspace"


def _default_sf():
    return ["AGENTS.md", "SOUL.md", "USER.md", "IDENTITY.md"]


@dataclass
class Config:
    # LLM provider
    api_key: str = ""
    model: str = "qwen-plus"
    base_url: str = "https://dashscope.aliyuncs.com/compatible-mode/v1"
    
    # Workspace paths (mirrors OpenClaw's workspace concept)
    workspace_dir: Path = field(default_factory=_default_wd)
    memory_dir: Path = None  # Set in __post_init__
    
    # System prompt files (loaded at startup)
    system_files: list = field(default_factory=_default_sf)
    
    # Memory files
    memory_file: str = "MEMORY.md"
    
    # Model settings
    max_tokens: int = 4096
    temperature: float = 0.7
    
    # Session limit
    max_tool_iterations: int = 20
    
    def __post_init__(self):
        # Ensure workspace_dir is a Path
        if isinstance(self.workspace_dir, str):
            self.workspace_dir = Path(self.workspace_dir)
        
        if self.memory_dir is None:
            self.memory_dir = self.workspace_dir / "memory"
        elif isinstance(self.memory_dir, str):
            self.memory_dir = Path(self.memory_dir)
        
        # Ensure directories exist
        self.workspace_dir.mkdir(parents=True, exist_ok=True)
        self.memory_dir.mkdir(parents=True, exist_ok=True)
        
        # Load API key from environment if not set
        if not self.api_key:
            self.api_key = os.environ.get("DASHSCOPE_API_KEY", "")


_default_config = None

def get_config() -> Config:
    global _default_config
    if _default_config is None:
        _default_config = Config()
    return _default_config
