from .schemas import CreateTicketArgs, EscalateArgs, LookupOrderArgs
from .store import create_ticket, escalate_to_human, lookup_order

TOOL_REGISTRY = {
    "lookup_order": lookup_order,
    "create_ticket": create_ticket,
    "escalate_to_human": escalate_to_human,
}

__all__ = [
    "TOOL_REGISTRY",
    "LookupOrderArgs",
    "CreateTicketArgs",
    "EscalateArgs",
    "lookup_order",
    "create_ticket",
    "escalate_to_human",
]
