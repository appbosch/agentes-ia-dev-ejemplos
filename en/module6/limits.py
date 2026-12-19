"""Lesson 6-3: hard limits in the write tool."""
from mock_erp import quotes

MAX_AMOUNT = 250_000  # MXN before VAT; above this a person decides
MAX_LINE_ITEMS = 30


def record_quote(quote: dict, email_id: str) -> dict:
    if len(quote.get("line_items", [])) > MAX_LINE_ITEMS:
        return {"error": "Too many line items: escalate to sales"}
    if quote.get("total", 0) > MAX_AMOUNT:
        quote["needs_review"] = True
        quote["review_reason"] = "Amount above the agent's limit"
    # The agent's identity can only insert with "pending" status (see mock_erp.ROLES).
    number = quotes.insert(quote, status="pending", source=email_id, identity="quotes-agent")
    return {"number": number, "status": "pending approval", "needs_review": quote.get("needs_review", False)}
