"""Lección 5-3: reintentos con espera creciente e idempotencia."""
import random
import time

from erp_simulado import ErrorTemporal, cotizaciones

TEMPORALES = (TimeoutError, ConnectionError, ErrorTemporal)


def con_reintentos(funcion, *args, intentos: int = 4, espera_base: float = 1.0, **kwargs):
    for i in range(intentos):
        try:
            return funcion(*args, **kwargs)
        except TEMPORALES:
            if i == intentos - 1:
                raise
            time.sleep(espera_base * (2 ** i) + random.random() * espera_base)


def registrar_cotizacion_idempotente(cot: dict, correo_id: str) -> str:
    existente = cotizaciones.por_origen(correo_id)  # llave de idempotencia
    if existente:
        return existente["folio"]
    return cotizaciones.insertar(cot, estado="pendiente", origen=correo_id)
