"""Lección 2-1: una sola llamada; el modelo propone, tú decides."""
import os
import sys

from dotenv import load_dotenv
from google import genai
from google.genai import types

from modulo2.herramientas import buscar_producto

load_dotenv()
cliente = genai.Client()
config = types.GenerateContentConfig(
    tools=[buscar_producto],
    automatic_function_calling=types.AutomaticFunctionCallingConfig(disable=True),
)
solicitud = " ".join(sys.argv[1:]) or "Necesito 50 válvulas de bola de 2 pulgadas"
r = cliente.models.generate_content(model=os.getenv("MODELO_NUBE", "gemini-3.6-flash"), contents=solicitud, config=config)
for llamada in r.function_calls or []:
    print(llamada.id, llamada.name, llamada.args)
if not r.function_calls:
    print("Sin llamadas:", r.text)
