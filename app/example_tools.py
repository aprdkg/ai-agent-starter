"""Two example tools backed by in-memory data. Replace them with calls to
your CRM, ERP, database or internal API."""
from .tools import ToolRegistry

registry = ToolRegistry()

ORDERS = {
    "A-1001": {"status": "shipped", "eta": "2026-12-10"},
    "A-1002": {"status": "processing", "eta": None},
}
TICKETS = []


@registry.register(
    name="get_order_status",
    description="Look up the status of an order by its id, for example A-1001.",
    parameters={
        "type": "object",
        "properties": {"order_id": {"type": "string"}},
        "required": ["order_id"],
    },
)
def get_order_status(order_id: str):
    order = ORDERS.get(order_id)
    if order is None:
        return {"found": False}
    return {"found": True, **order}


@registry.register(
    name="create_support_ticket",
    description="Create a support ticket when the user needs a human to follow up.",
    parameters={
        "type": "object",
        "properties": {"subject": {"type": "string"}, "details": {"type": "string"}},
        "required": ["subject", "details"],
    },
)
def create_support_ticket(subject: str, details: str):
    ticket = {"id": f"T-{len(TICKETS) + 1}", "subject": subject, "details": details}
    TICKETS.append(ticket)
    return ticket
