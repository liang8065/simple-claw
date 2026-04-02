"""
Simple-Claw — A minimal OpenClaw implementation
Main CLI entry point.

Usage:
    python src/main.py          # Interactive mode
    python src/main.py <prompt> # One-shot mode
"""
import sys
import os

# Add src to path so imports work
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from agent import Agent
from config import get_config


def print_banner():
    print(r"""
 ╔══════════════════════════════════════════════╗
 ║    🦀  S I M P L E - C L A W                ║
 ║    A minimal OpenClaw implementation         ║
 ║    Agent loop + Tools + Workspace + Memory   ║
 ╚══════════════════════════════════════════════╝
    """)


def print_help():
    print("""
Commands:
  <text>          Send a message to the agent
  /help           Show this help
  /reset          Clear conversation history
  /memory [query] Search memory
  /tools          List available tools
  /status         Show current status
  /quit or /exit  Exit
    """)


def interactive_mode(agent: Agent):
    """Interactive REPL — like OpenClaw's CLI TUI mode."""
    print_banner()
    print("Interactive mode. Type 'help for commands.")
    print(f"Model: {agent.config.model} | Workspace: {agent.config.workspace_dir}")
    print("-" * 50)
    
    while True:
        try:
            user_input = input("\n🦀 You: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\n👋 Bye!")
            break
        
        if not user_input:
            continue
        
        # Handle commands
        if user_input.startswith("/"):
            cmd = user_input.lower().split()[0]
            args = user_input.split(" ", 1)[1] if " " in user_input else ""
            
            if cmd in ("/quit", "/exit", "/q"):
                print("👋 Bye!")
                break
            elif cmd == "/help":
                print_help()
            elif cmd == "/reset":
                agent.reset()
                print("🔄 Session cleared.")
            elif cmd == "/tools":
                tools = agent.tools.tool_list()
                print("\n📦 Available Tools:")
                for t in tools:
                    print(f"  • {t['name']}: {t['description']}")
            elif cmd == "/memory":
                if args:
                    results = agent.memory.search(args)
                    if results:
                        print("\n🧠 Memory Results:")
                        for r in results:
                            print(f"  {r}")
                    else:
                        print("No memory found.")
                else:
                    mf = agent.config.workspace_dir / agent.config.memory_file
                    if mf.exists():
                        print(f"\n🧠 MEMORY.md:\n{mf.read_text(encoding='utf-8')[:1000]}")
                    else:
                        print("No MEMORY.md found.")
            elif cmd == "/status":
                print(f"\n📊 Status:")
                print(f"  Model: {agent.config.model}")
                print(f"  History turns: {len(agent.history)}")
                print(f"  Workspace: {agent.config.workspace_dir}")
                print(f"  API Key set: {'Yes' if agent.config.api_key else 'No'}")
            else:
                print(f"Unknown command: {cmd}. Type /help for commands.")
            continue
        
        # Normal message — send to agent
        print("\n🦀 Thinking...")
        try:
            response = agent.think(user_input)
            print(f"\n🦀 Agent: {response}")
        except Exception as e:
            print(f"\n❌ Error: {e}")


def one_shot_mode(agent: Agent, prompt: str):
    """One-shot mode — for scripting/piping."""
    response = agent.think(prompt)
    print(response)
    agent.close()


def main():
    config = get_config()
    
    if not config.api_key:
        print(" Error: No API key found.")
        print(" Set DASHSCOPE_API_KEY environment variable:")
        print("   export DASHSCOPE_API_KEY='your-key'")
        sys.exit(1)
    
    agent = Agent(config)
    
    if len(sys.argv) > 1:
        # One-shot: python src/main.py "your prompt"
        prompt = " ".join(sys.argv[1:])
        one_shot_mode(agent, prompt)
    else:
        # Interactive mode
        try:
            interactive_mode(agent)
        finally:
            agent.close()


if __name__ == "__main__":
    main()
