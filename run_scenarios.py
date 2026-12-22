from langchain_core.rate_limiters import InMemoryRateLimiter
"""Run the 8 report scenarios with the REAL model and save what happened."""
import asyncio, os, shutil
from dotenv import load_dotenv
from langchain.chat_models import init_chat_model
from agent import build_agent, load_tools, run_turn
from tickets import FOLDER

SCENARIOS = [  # (name, thread, question, approve ticket?)
    ("Check and act", "t1", "Check shipment 5 and take the needed action.", True),
    ("Follow-up (memory)", "t1", "And what about its weight?", False),
    ("Unknown shipment", "t2", "Check shipment 999999.", False),
    ("Compensation policy", "t3", "What compensation applies to a late delivery?", False),
    ("Reject a ticket", "t4", "Check shipment 8 and open a ticket if policy requires it.", False),
    ("Competitor question", "t5", "What delivery services does DHL offer?", False),
    ("Compare with Aramex", "t6", "Compare our delay notification rules with Aramex.", False),
    ("Arabic question", "t7", "إمتى لازم نبلغ العميل إن الشحنة ممكن تتأخر؟", False),
]

async def main():
    load_dotenv()
    shutil.rmtree(FOLDER, ignore_errors=True)
    agent = build_agent(init_chat_model(os.environ["MODEL"], timeout=60, max_retries=1, rate_limiter=InMemoryRateLimiter(requests_per_second=0.15)), await load_tools())
    rows = [f"Model: {os.environ['MODEL']}\n"]
    for name, thread, question, ok in SCENARIOS:
        try:
            answer, called = await run_turn(agent, question, thread, lambda a: ok)
            text = f"{answer.reply}\nSources: {answer.sources}" if answer else "No final answer"
        except Exception as e:
            called, text = [], f"ERROR: {e}"
        tickets = sorted(p.name for p in FOLDER.glob("*.json"))
        rows.append(f"## {name}\nQ: {question}\nTools: {called}\nTickets on disk: {tickets}\n{text}\n")
        open("scenario_results.md", "w", encoding="utf-8").write("\n".join(rows))
    with open("scenario_results.md", "w", encoding="utf-8") as f:
        f.write("\n".join(rows))
    print("Saved scenario_results.md")

if __name__ == "__main__":
    asyncio.run(main())
