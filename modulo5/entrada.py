"""Lección 5-4: webhook que verifica la firma y encola.  uvicorn modulo5.entrada:app --port 8001"""
import hashlib
import hmac
import os

from dotenv import load_dotenv
from fastapi import FastAPI, Header, HTTPException, Request
from pydantic import BaseModel

from modulo5 import cola

load_dotenv()
SECRETO_WEBHOOK = os.environ["SECRETO_WEBHOOK"].encode()
app = FastAPI()


class EventoCorreo(BaseModel):
    id: str
    remitente: str
    asunto: str
    cuerpo: str


def firmar(cuerpo: bytes) -> str:
    return hmac.new(SECRETO_WEBHOOK, cuerpo, hashlib.sha256).hexdigest()


@app.post("/eventos/correo")
async def correo_recibido(request: Request, x_firma: str = Header(...)):
    cuerpo = await request.body()
    if len(cuerpo) > 100_000 or not hmac.compare_digest(firmar(cuerpo), x_firma):
        raise HTTPException(status_code=401)
    evento = EventoCorreo.model_validate_json(cuerpo)
    cola.publicar(evento.model_dump())
    return {"ok": True}
