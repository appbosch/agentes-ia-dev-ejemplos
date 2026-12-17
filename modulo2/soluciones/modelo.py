"""Solución de la lección 2-4.

Formato propio de mensajes (independiente del proveedor):
    {"rol": "usuario", "texto": "..."}
    {"rol": "modelo", "texto": "...", "llamadas": [Llamada, ...], "original": <respuesta del proveedor>}
    {"rol": "herramienta", "id": "...", "nombre": "...", "resultado": {...}}
"""
import os
import uuid
from typing import Callable

import ollama
from google import genai
from google.genai import types

from modulo2.modelo import Llamada, Modelo, Respuesta


class GeminiModelo:
    def __init__(self, nombre: str, instrucciones: str | None = None):
        self.nombre, self.cliente, self.instrucciones = nombre, genai.Client(), instrucciones

    def _contenidos(self, mensajes: list[dict]) -> list:
        out, resultados = [], []
        for m in mensajes:
            if m["rol"] != "herramienta" and resultados:
                out.append(types.Content(role="user", parts=resultados)); resultados = []
            if m["rol"] == "usuario":
                out.append(types.Content(role="user", parts=[types.Part(text=m["texto"])]))
            elif m["rol"] == "modelo":
                out.append(m["original"])  # contenido completo, con firmas de razonamiento
            else:
                resultados.append(types.Part(function_response=types.FunctionResponse(
                    id=m["id"], name=m["nombre"], response={"resultado": m["resultado"]})))
        if resultados:
            out.append(types.Content(role="user", parts=resultados))
        return out

    def responder(self, mensajes: list[dict], herramientas: list[Callable]) -> Respuesta:
        config = types.GenerateContentConfig(
            system_instruction=self.instrucciones, tools=herramientas,
            automatic_function_calling=types.AutomaticFunctionCallingConfig(disable=True))
        r = self.cliente.models.generate_content(model=self.nombre, contents=self._contenidos(mensajes), config=config)
        llamadas = [Llamada(id=c.id or str(uuid.uuid4()), nombre=c.name, argumentos=dict(c.args or {})) for c in (r.function_calls or [])]
        resp = Respuesta(texto=None if llamadas else r.text, llamadas=llamadas)
        resp.original = r.candidates[0].content  # type: ignore[attr-defined]
        return resp


class OllamaModelo:
    def __init__(self, nombre: str, instrucciones: str | None = None):
        self.nombre, self.instrucciones = nombre, instrucciones

    def _mensajes(self, mensajes: list[dict]) -> list[dict]:
        out = [{"role": "system", "content": self.instrucciones}] if self.instrucciones else []
        for m in mensajes:
            if m["rol"] == "usuario":
                out.append({"role": "user", "content": m["texto"]})
            elif m["rol"] == "modelo":
                out.append(m["original"])
            else:
                out.append({"role": "tool", "content": str(m["resultado"]), "tool_name": m["nombre"]})
        return out

    def responder(self, mensajes: list[dict], herramientas: list[Callable]) -> Respuesta:
        r = ollama.chat(model=self.nombre, messages=self._mensajes(mensajes), tools=herramientas)
        llamadas = [Llamada(id=str(uuid.uuid4()), nombre=t.function.name, argumentos=dict(t.function.arguments or {}))
                    for t in (r.message.tool_calls or [])]
        resp = Respuesta(texto=None if llamadas else r.message.content, llamadas=llamadas)
        resp.original = r.message  # type: ignore[attr-defined]
        return resp


def crear_modelo(instrucciones: str | None = None) -> Modelo:
    if os.getenv("PROVEEDOR", "gemini") == "ollama":
        return OllamaModelo(os.getenv("MODELO_LOCAL", "gemma3"), instrucciones)
    return GeminiModelo(os.getenv("MODELO_NUBE", "gemini-3.6-flash"), instrucciones)


def correr(modelo: Modelo, solicitud: str, herramientas: dict[str, Callable], max_pasos: int = 8) -> str:
    """El ciclo de la lección 2-2, pero solo conoce la interfaz Modelo."""
    mensajes: list[dict] = [{"rol": "usuario", "texto": solicitud}]
    for _ in range(max_pasos):
        r = modelo.responder(mensajes, list(herramientas.values()))
        if not r.llamadas:
            return r.texto or ""
        mensajes.append({"rol": "modelo", "llamadas": r.llamadas, "original": r.original})  # type: ignore[attr-defined]
        for ll in r.llamadas:
            f = herramientas.get(ll.nombre)
            try:
                res = f(**ll.argumentos) if f else {"error": "Herramienta no permitida"}
            except Exception as e:
                res = {"error": str(e)}
            mensajes.append({"rol": "herramienta", "id": ll.id, "nombre": ll.nombre, "resultado": res})
    raise RuntimeError("Límite de pasos: pasar a una persona")


if __name__ == "__main__":
    import sys

    from dotenv import load_dotenv

    from modulo2.agente import INSTRUCCIONES
    from modulo2.herramientas import HERRAMIENTAS

    load_dotenv()
    print(correr(crear_modelo(INSTRUCCIONES), " ".join(sys.argv[1:]) or "50 VAL-200 para RFC ABA010101AA1", HERRAMIENTAS))
