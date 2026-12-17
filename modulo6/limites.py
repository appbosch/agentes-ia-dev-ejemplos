"""Lección 6-3: límites duros en la herramienta de escritura."""
from erp_simulado import cotizaciones

MONTO_MAXIMO = 250_000  # MXN antes de IVA; arriba de esto decide una persona
MAX_PARTIDAS = 30


def registrar_cotizacion(cotizacion: dict, correo_id: str) -> dict:
    if len(cotizacion.get("partidas", [])) > MAX_PARTIDAS:
        return {"error": "Demasiadas partidas: escalar a ventas"}
    if cotizacion.get("total", 0) > MONTO_MAXIMO:
        cotizacion["requiere_revision"] = True
        cotizacion["motivo_revision"] = "Monto mayor al límite del agente"
    # La identidad del agente solo puede insertar con estado "pendiente" (ver erp_simulado.ROLES).
    folio = cotizaciones.insertar(cotizacion, estado="pendiente", origen=correo_id, identidad="agente-cotizaciones")
    return {"folio": folio, "estado": "pendiente de aprobación", "requiere_revision": cotizacion.get("requiere_revision", False)}
