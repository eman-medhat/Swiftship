from langchain_core.rate_limiters import InMemoryRateLimiter
"""Agent orchestration and command-line loop."""
import asyncio, os, sys
from pathlib import Path
from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain.agents.middleware import (HumanInTheLoopMiddleware, ModelCallLimitMiddleware,
                                         ModelRetryMiddleware, wrap_tool_call)
from langchain.chat_models import init_chat_model
from langchain_core.messages import ToolMessage
from langchain_mcp_adapters.client import MultiServerMCPClient
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.types import Command
from prompts import SYSTEM_PROMPT
from rag import search_policies
from schemas import Answer
from tickets import create_ticket
from web import search_competitors

ROOT = Path(__file__).parent
MAX_MODEL_CALLS = 8

@wrap_tool_call
async def handle_tool_errors(request, handler):
    """Bad input or a crashing tool becomes a message the model can react to."""
    try:
        return await handler(request)
    except Exception as e:
        return ToolMessage(content=f"Tool error: {e}", status="error",
                           tool_call_id=request.tool_call["id"])

async def load_tools():
    client = MultiServerMCPClient({"shipping": {
        "command": sys.executable, "args": [str(ROOT / "mcp_server.py")], "transport": "stdio"}})
    return await client.get_tools() + [search_policies, search_competitors, create_ticket]

def build_agent(model, tools):
    return create_agent(
        model, tools, system_prompt=SYSTEM_PROMPT, response_format=Answer,
        checkpointer=InMemorySaver(),
        middleware=[ModelCallLimitMiddleware(run_limit=MAX_MODEL_CALLS, exit_behavior="end"),
                    ModelRetryMiddleware(max_retries=2),
                    handle_tool_errors,
                    HumanInTheLoopMiddleware(interrupt_on={"create_ticket": True})])

async def run_turn(agent, question, thread_id, approve):
    """Run one user turn. Returns this turn's Answer (or None) and the tools called."""
    config = {"configurable": {"thread_id": thread_id}}
    payload = {"messages": [{"role": "user", "content": question}]}
    answer, called, seen = None, [], set()
    while True:
        pending = None
        async for step in agent.astream(payload, config, stream_mode="updates"):
            for node, update in step.items():
                if node == "__interrupt__":
                    pending = update[0].value["action_requests"]
                    continue
                update = update or {}
                answer = update.get("structured_response") or answer
                for m in update.get("messages", []):
                    if m.id in seen:  # approval step re-emits the same message
                        continue
                    seen.add(m.id)
                    m.pretty_print()  # visible lifecycle
                    called += [c["name"] for c in getattr(m, "tool_calls", []) if c["name"] != "Answer"]
        if not pending:
            return answer, list(dict.fromkeys(called))
        payload = Command(resume={"decisions": [
            {"type": "approve"} if approve(a) else {"type": "reject", "message": "User rejected."}
            for a in pending]})

def ask_human(action):
    return input(f"Approve {action['name']} {action['args']}? [y/n] ").strip().lower() == "y"

async def main():
    load_dotenv()
    agent = build_agent(init_chat_model(os.environ["MODEL"], timeout=60, max_retries=1, rate_limiter=InMemoryRateLimiter(requests_per_second=0.15)), await load_tools())
    while (q := input("\nYou (exit to quit): ").strip()) != "exit":
        if not q:
            continue
        try:
            answer, _ = await run_turn(agent, q, "cli", ask_human)
            if answer:
                print(f"\nAnswer: {answer.reply}\nSources: {answer.sources}")
            else:
                print("\nNo final answer (step limit reached).")
        except Exception as e:
            print(f"Error: {e}")

if __name__ == "__main__":
    asyncio.run(main())
