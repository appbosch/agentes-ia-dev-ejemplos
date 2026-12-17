"""Lección 4-3: búsqueda como herramienta y validación de citas."""
import json
from datetime import date
from pathlib import Path

import numpy as np


class Indice:
    def __init__(self, ruta: str = "indice.json", embedder=None):
        datos = json.loads(Path(ruta).read_text())
        self.modelo, self.fragmentos = datos["modelo"], datos["fragmentos"]
        self.embedder = embedder  # función texto -> vector (el mismo modelo con el que se indexó)

    def buscar(self, pregunta: str, k: int = 4, vigente_al: str | None = None) -> list[dict]:
        q = np.array(self.embedder(pregunta))
        candidatos = [f for f in self.fragmentos if not vigente_al or f["vigencia"] <= vigente_al]
        def sim(f):
            v = np.array(f["vector"])
            return float(q @ v / (np.linalg.norm(q) * np.linalg.norm(v)))
        return sorted(candidatos, key=sim, reverse=True)[:k]


class RegistroEjecucion:
    def __init__(self):
        self.fragmentos_vistos: set[str] = set()


def crear_buscar_politica(indice: Indice, registro: RegistroEjecucion):
    def buscar_politica(pregunta: str) -> list[dict]:
        """Busca en las condiciones comerciales vigentes. Devuelve fragmentos con id.
        Cita el id de cada fragmento que uses en tu respuesta."""
        resultados = indice.buscar(pregunta, k=4, vigente_al=date.today().isoformat())
        registro.fragmentos_vistos.update(r["id"] for r in resultados)
        return [{"id": r["id"], "texto": r["texto"]} for r in resultados]
    return buscar_politica


def validar_citas(citas: list[str], vistos: set[str]) -> list[str]:
    """Devuelve las citas que no salieron de la búsqueda (inventadas)."""
    return [c for c in citas if c not in vistos]
