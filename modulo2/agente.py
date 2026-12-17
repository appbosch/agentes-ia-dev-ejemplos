"""Lección 2-2: el ciclo completo del agente, a mano."""
import os
import sys

from dotenv import load_dotenv
from google import genai
from google.genai import types

from modulo2.herramientas import HERRAMIENTAS

load_dotenv()
MODELO = os.getenv("MODELO_NUBE", "gemini-3.6-flash")
MAX_PASOS = int(os.getenv("MAX_PASOS", "8"))
INSTRUCCIONES = """Eres el asistente de cotizaciones de una distribuidora industrial en Guadalajara.
1. Identifica los productos y cantidades que pide el cliente.
2. Usa buscar_producto y consultar_existencias para cada uno.
3. Si el cliente da su RFC, usa precio_cliente; nunca inventes precios.
4. Si no encuentras un producto o no hay existencias, dilo con claridad.
5. Responde con una tabla de partidas: SKU, cantidad, existencia y precio si lo tienes."""

cliente = genai.Client()
config = types.GenerateContentConfig(
    system_instruction=INSTRUCCIONES,
    tools=list(HERRAMIENTAS.values()),
    automatic_function_calling=types.AutomaticFunctionCallingConfig(disable=True),
)


def correr(solicitud: str, verbose: bool = True) -> str:
    contenidos = [types.Content(role="user", parts=[types.Part(text=solicitud)])]
    for paso in range(MAX_PASOS):
        r = cliente.models.generate_content(model=MODELO, contents=contenidos, config=config)
        if not r.function_calls:
            return r.text
        contenidos.append(r.candidates[0].content)  # conserva el contenido completo
        partes = []
        for llamada in r.function_calls:
            funcion = HERRAMIENTAS.get(llamada.name)
            try:
                resultado = funcion(**(llamada.args or {})) if funcion else {"error": "Herramienta no permitida"}
            except Exception as e:  # el error regresa al modelo
                resultado = {"error": str(e)}
            if verbose:
                print(f"[paso {paso + 1}] {llamada.name}({llamada.args}) -> {resultado}")
            partes.append(types.Part(function_response=types.FunctionResponse(
                id=llamada.id, name=llamada.name, response={"resultado": resultado})))
        contenidos.append(types.Content(role="user", parts=partes))
    raise RuntimeError("Límite de pasos: pasar a una persona")


if __name__ == "__main__":
    print(correr(" ".join(sys.argv[1:]) or "50 válvulas VAL-200 y 20 codos de 2 pulgadas para RFC ABA010101AA1"))
