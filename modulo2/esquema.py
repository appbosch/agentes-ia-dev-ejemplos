"""Lección 2-3: salida estructurada y validaciones de negocio en código."""
from pydantic import BaseModel, Field


class Partida(BaseModel):
    sku: str
    cantidad: int = Field(gt=0)
    precio_unitario: float = Field(gt=0)


class Cotizacion(BaseModel):
    cliente: str
    partidas: list[Partida]
    total: float
    requiere_revision: bool = False
    motivo_revision: str | None = None
    citas: list[str] = []


def total_correcto(cot: Cotizacion) -> bool:
    return abs(cot.total - sum(p.cantidad * p.precio_unitario for p in cot.partidas)) < 0.01


if __name__ == "__main__":
    import os

    from dotenv import load_dotenv
    from google import genai
    from google.genai import types

    load_dotenv()
    cliente = genai.Client()
    config_final = types.GenerateContentConfig(
        system_instruction="Arma la cotización con los datos que se te dan. No inventes precios.",
        response_mime_type="application/json",
        response_schema=Cotizacion,
    )
    datos = "Cliente Aceros del Bajío. 50 VAL-200 a $825.00 y 20 COD-200 a $96.00."
    r = cliente.models.generate_content(model=os.getenv("MODELO_NUBE", "gemini-3.6-flash"), contents=datos, config=config_final)
    cot: Cotizacion = r.parsed
    print(cot.model_dump_json(indent=2))
    print("Total correcto:", total_correcto(cot))
