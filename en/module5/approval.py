"""Lesson 5-2: the agent proposes, a person sends. Example approval screen.

Run:  uvicorn module5.approval:app --reload   and open http://127.0.0.1:8000
"""
from html import escape

from fastapi import FastAPI, Form
from fastapi.responses import HTMLResponse, RedirectResponse

from mock_erp import quotes

app = FastAPI()


def record_quote(quote: dict, email_id: str) -> dict:
    """Saves the quote as a draft pending approval. It doesn't send it."""
    existing = quotes.by_source(email_id)
    if existing:
        return {"number": existing["number"], "status": existing["status"]}
    number = quotes.insert(quote, status="pending", source=email_id)
    return {"number": number, "status": "pending approval"}


def send_email(quote: dict) -> None:
    print(f"[simulated email] Quote {quote['number']} sent to {quote.get('customer')}")


@app.get("/", response_class=HTMLResponse)
def pending():
    rows = []
    for q in quotes.pending():
        items = "".join(f"<li>{escape(i['sku'])}: {i['quantity']} x ${i['unit_price']:,.2f}</li>" for i in q.get("line_items", []))
        reason = f"<p><b>Review:</b> {escape(q['review_reason'])}</p>" if q.get("review_reason") else ""
        rows.append(f"""<section><h3>{q['number']} · {escape(q.get('customer', ''))} · ${q.get('total', 0):,.2f}</h3>
<ul>{items}</ul>{reason}
<form method="post" action="/approve"><input type="hidden" name="number" value="{q['number']}">
<button>Approve and send</button></form></section>""")
    return "<h1>Pending quotes</h1>" + ("".join(rows) or "<p>Nothing pending.</p>")


@app.post("/approve")
def approve(number: str = Form(...)):
    user = "salesperson"  # in production: the person's session, with their permission
    quote = quotes.approve(number, by=user)
    send_email(quote)
    return RedirectResponse("/", status_code=303)
