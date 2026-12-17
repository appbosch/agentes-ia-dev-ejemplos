"""Lección 5-2: el agente propone, una persona envía. Pantalla de aprobación de ejemplo.

Corre:  uvicorn modulo5.aprobacion:app --reload   y abre http://127.0.0.1:8000
"""
from html import escape

from fastapi import FastAPI, Form
from fastapi.responses import HTMLResponse, RedirectResponse

from erp_simulado import cotizaciones

app = FastAPI()


def registrar_cotizacion(cotizacion: dict, correo_id: str) -> dict:
    """Guarda la cotización como borrador pendiente de aprobación. No la envía."""
    existente = cotizaciones.por_origen(correo_id)
    if existente:
        return {"folio": existente["folio"], "estado": existente["estado"]}
    folio = cotizaciones.insertar(cotizacion, estado="pendiente", origen=correo_id)
    return {"folio": folio, "estado": "pendiente de aprobación"}


def enviar_correo(cot: dict) -> None:
    print(f"[correo simulado] Cotización {cot['folio']} enviada a {cot.get('cliente')}")


@app.get("/", response_class=HTMLResponse)
def pendientes():
    filas = []
    for c in cotizaciones.pendientes():
        partidas = "".join(f"<li>{escape(p['sku'])}: {p['cantidad']} x ${p['precio_unitario']:,.2f}</li>" for p in c.get("partidas", []))
        motivo = f"<p><b>Revisar:</b> {escape(c['motivo_revision'])}</p>" if c.get("motivo_revision") else ""
        filas.append(f"""<section><h3>{c['folio']} · {escape(c.get('cliente', ''))} · ${c.get('total', 0):,.2f}</h3>
<ul>{partidas}</ul>{motivo}
<form method="post" action="/aprobar"><input type="hidden" name="folio" value="{c['folio']}">
<button>Aprobar y enviar</button></form></section>""")
    return "<h1>Cotizaciones pendientes</h1>" + ("".join(filas) or "<p>Sin pendientes.</p>")


@app.post("/aprobar")
def aprobar(folio: str = Form(...)):
    usuario = "vendedor"  # en producción: la sesión de la persona, con su permiso
    cot = cotizaciones.aprobar(folio, por=usuario)
    enviar_correo(cot)
    return RedirectResponse("/", status_code=303)
