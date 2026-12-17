"""Lección 2-4: una capa propia para el modelo. Completa los TODO; la solución está en soluciones/modelo.py."""
import os
from dataclasses import dataclass, field
from typing import Callable, Protocol


@dataclass
class Llamada:
    id: str
    nombre: str
    argumentos: dict


@dataclass
class Respuesta:
    texto: str | None = None
    llamadas: list[Llamada] = field(default_factory=list)


class Modelo(Protocol):
    def responder(self, mensajes: list[dict], herramientas: list[Callable]) -> Respuesta: ...


class GeminiModelo:
    def __init__(self, nombre: str):
        self.nombre = nombre

    def responder(self, mensajes: list[dict], herramientas: list[Callable]) -> Respuesta:
        raise NotImplementedError("TODO: convierte mensajes a types.Content y llama a generate_content")


class OllamaModelo:
    def __init__(self, nombre: str):
        self.nombre = nombre

    def responder(self, mensajes: list[dict], herramientas: list[Callable]) -> Respuesta:
        raise NotImplementedError("TODO: llama a ollama.chat con tools=herramientas")


def crear_modelo() -> Modelo:
    if os.getenv("PROVEEDOR", "gemini") == "ollama":
        return OllamaModelo(os.getenv("MODELO_LOCAL", "gemma3"))
    return GeminiModelo(os.getenv("MODELO_NUBE", "gemini-3.6-flash"))
