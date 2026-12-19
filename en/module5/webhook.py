"""Lesson 5-4: a webhook that verifies the signature and enqueues.  uvicorn module5.webhook:app --port 8001"""
import hashlib
import hmac
import os

from dotenv import load_dotenv
from fastapi import FastAPI, Header, HTTPException, Request
from pydantic import BaseModel

from module5 import queue_store

load_dotenv()
WEBHOOK_SECRET = os.environ["WEBHOOK_SECRET"].encode()
app = FastAPI()


class EmailEvent(BaseModel):
    id: str
    sender: str
    subject: str
    body: str


def sign(body: bytes) -> str:
    return hmac.new(WEBHOOK_SECRET, body, hashlib.sha256).hexdigest()


@app.post("/events/email")
async def email_received(request: Request, x_signature: str = Header(...)):
    body = await request.body()
    if len(body) > 100_000 or not hmac.compare_digest(sign(body), x_signature):
        raise HTTPException(status_code=401)
    event = EmailEvent.model_validate_json(body)
    queue_store.publish(event.model_dump())
    return {"ok": True}
