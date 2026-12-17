"""Lección 7-5: costo por ejecución con los tokens que reporta cada respuesta."""
import os


class PresupuestoExcedido(RuntimeError):
    pass


def precios() -> dict[str, float]:
    return {"entrada": float(os.environ["PRECIO_ENTRADA"]), "salida": float(os.environ["PRECIO_SALIDA"])}


def acumular(uso: dict, respuesta) -> None:
    m = respuesta.usage_metadata
    uso["entrada"] = uso.get("entrada", 0) + (m.prompt_token_count or 0)
    uso["salida"] = uso.get("salida", 0) + (m.candidates_token_count or 0)


def costo_mxn(uso: dict, precio_por_millon: dict[str, float]) -> float:
    return sum(uso.get(k, 0) / 1_000_000 * precio_por_millon[k] for k in precio_por_millon)


def revisar_presupuesto(uso: dict, precio_por_millon: dict[str, float], presupuesto_mxn: float) -> None:
    if costo_mxn(uso, precio_por_millon) > presupuesto_mxn:
        raise PresupuestoExcedido("Pasar a una persona")
