from enum import Enum
from typing import Literal

from pydantic import BaseModel, Field


class IssueCategory(str, Enum):
    payment = "payment"
    shipping = "shipping"
    login = "login"
    app_crash = "app_crash"
    other = "other"


class LookupOrderArgs(BaseModel):
    order_id: str = Field(
        ...,
        min_length=3,
        max_length=32,
        pattern=r"^ORD-[A-Z0-9]+$",
        description="Order id like ORD-1001",
    )


class CreateTicketArgs(BaseModel):
    issue: str = Field(..., min_length=8, max_length=500)
    category: IssueCategory
    order_id: str | None = Field(default=None, pattern=r"^ORD-[A-Z0-9]+$")
    urgency: Literal["low", "medium", "high"] = "medium"


class EscalateArgs(BaseModel):
    reason: str = Field(..., min_length=8, max_length=300)
    emotion_label: str | None = None
    emotion_score: float | None = Field(default=None, ge=0.0, le=1.0)
    ticket_id: str | None = None


TOOL_JSON_SCHEMAS = [
    {
        "name": "lookup_order",
        "description": "Look up mock order status, items, and delivery estimate by order_id.",
        "parameters": LookupOrderArgs.model_json_schema(),
    },
    {
        "name": "create_ticket",
        "description": "Create a support ticket. Requires explicit user confirmation before write.",
        "parameters": CreateTicketArgs.model_json_schema(),
    },
    {
        "name": "escalate_to_human",
        "description": "Escalate to a human agent. Prefer when emotion distress is high or tools fail.",
        "parameters": EscalateArgs.model_json_schema(),
    },
]
