import json
from datetime import datetime, timezone
from pathlib import Path
from uuid import uuid4

from pydantic import ValidationError

from src.config import DATA_DIR
from src.tools.schemas import CreateTicketArgs, EscalateArgs, LookupOrderArgs

ORDERS_PATH = DATA_DIR / "mock_orders.json"
TICKETS_PATH = DATA_DIR / "mock_tickets.json"


def _load_json(path: Path, default):
    if not path.exists():
        return default
    return json.loads(path.read_text(encoding="utf-8"))


def _save_json(path: Path, payload) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2), encoding="utf-8")


def lookup_order(order_id: str) -> dict:
    try:
        args = LookupOrderArgs(order_id=order_id)
    except ValidationError as exc:
        return {"ok": False, "error": exc.errors(), "evidence": None}
    orders = _load_json(ORDERS_PATH, [])
    for row in orders:
        if row.get("order_id") == args.order_id:
            return {
                "ok": True,
                "order": row,
                "evidence": {"type": "record", "record_id": args.order_id},
            }
    return {
        "ok": False,
        "error": f"Order {args.order_id} not found",
        "evidence": None,
    }


def create_ticket(
    issue: str,
    category: str,
    order_id: str | None = None,
    urgency: str = "medium",
    *,
    confirmed: bool = False,
) -> dict:
    if not confirmed:
        return {
            "ok": False,
            "needs_confirmation": True,
            "preview": {
                "issue": issue,
                "category": category,
                "order_id": order_id,
                "urgency": urgency,
            },
        }
    try:
        args = CreateTicketArgs(
            issue=issue, category=category, order_id=order_id, urgency=urgency
        )
    except ValidationError as exc:
        return {"ok": False, "error": exc.errors(), "evidence": None}
    tickets = _load_json(TICKETS_PATH, [])
    ticket_id = f"TKT-{uuid4().hex[:8].upper()}"
    row = {
        "ticket_id": ticket_id,
        "issue": args.issue,
        "category": args.category.value,
        "order_id": args.order_id,
        "urgency": args.urgency,
        "created_at": datetime.now(timezone.utc).isoformat(),
        "status": "open",
    }
    tickets.append(row)
    _save_json(TICKETS_PATH, tickets)
    return {
        "ok": True,
        "ticket": row,
        "evidence": {"type": "record", "record_id": ticket_id},
    }


def escalate_to_human(
    reason: str,
    emotion_label: str | None = None,
    emotion_score: float | None = None,
    ticket_id: str | None = None,
    *,
    confirmed: bool = False,
    **_extra,
) -> dict:
    if not confirmed:
        return {
            "ok": False,
            "needs_confirmation": True,
            "preview": {
                "reason": reason,
                "emotion_label": emotion_label,
                "emotion_score": emotion_score,
                "ticket_id": ticket_id,
            },
        }
    try:
        args = EscalateArgs(
            reason=reason,
            emotion_label=emotion_label,
            emotion_score=emotion_score,
            ticket_id=ticket_id,
        )
    except ValidationError as exc:
        return {"ok": False, "error": exc.errors(), "evidence": None}
    case_id = f"ESC-{uuid4().hex[:8].upper()}"
    return {
        "ok": True,
        "escalation": {
            "case_id": case_id,
            "reason": args.reason,
            "emotion_label": args.emotion_label,
            "emotion_score": args.emotion_score,
            "ticket_id": args.ticket_id,
            "queue": "human_helpdesk",
            "created_at": datetime.now(timezone.utc).isoformat(),
        },
        "evidence": {"type": "record", "record_id": case_id},
    }
