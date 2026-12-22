"""The only tool with side effects. Also paused for human approval in agent.py."""
import json
from datetime import datetime
from pathlib import Path
from typing import Literal
from langchain_core.tools import tool
from schemas import TicketResult
from shipping import find_row

FOLDER = Path(__file__).parent / "tickets"

@tool
def create_ticket(shipment_id: int, priority: Literal["low", "medium", "high"], reason: str) -> str:
    """Open a follow-up ticket for an existing shipment. Only one ticket per shipment."""
    def fail(msg):
        return TicketResult(saved=False, error=msg).model_dump_json()
    if not reason.strip():
        return fail("Reason is required")
    if find_row(shipment_id) is None:
        return fail(f"No shipment with ID {shipment_id}")
    FOLDER.mkdir(exist_ok=True)
    path = FOLDER / f"ticket_{shipment_id}.json"
    try:
        with path.open("x", encoding="utf-8") as f:  # "x" refuses to overwrite
            json.dump({"shipment_id": shipment_id, "priority": priority, "reason": reason.strip(),
                       "created": datetime.now().isoformat(timespec="seconds")}, f, ensure_ascii=False)
    except FileExistsError:
        return fail(f"Duplicate: a ticket already exists for shipment {shipment_id}")
    return TicketResult(saved=True, file=path.name).model_dump_json()
