"""ERP simulado de una distribuidora industrial (datos ilustrativos).

Sustituye al ERP real en todos los ejercicios del curso. No guarda nada en disco:
cada proceso arranca con los mismos datos.

Variables de entorno:
    ERP_FALLAS   Probabilidad (0 a 1) de que una consulta falle con un error temporal (lección 5-3).
"""
from __future__ import annotations

import os
import random
import unicodedata
from dataclasses import dataclass, field


class ErrorTemporal(ConnectionError):
    """Falla temporal del ERP: se puede reintentar."""


def _falla_simulada() -> None:
    prob = float(os.getenv("ERP_FALLAS", "0") or 0)
    if prob and random.random() < prob:
        raise ErrorTemporal("El ERP no respondió a tiempo")


def _norm(s: str) -> str:
    s = unicodedata.normalize("NFD", s.lower())
    return "".join(c for c in s if unicodedata.category(c) != "Mn")


PRODUCTOS = [
    {"sku": "VAL-200", "descripcion": "Válvula de bola 2 pulgadas acero inoxidable", "unidad": "pieza"},
    {"sku": "VAL-100", "descripcion": "Válvula de bola 1 pulgada acero inoxidable", "unidad": "pieza"},
    {"sku": "VAL-075", "descripcion": "Válvula de compuerta 3/4 pulgada bronce", "unidad": "pieza"},
    {"sku": "COD-200", "descripcion": "Codo 90 grados 2 pulgadas acero al carbón", "unidad": "pieza"},
    {"sku": "COD-100", "descripcion": "Codo 90 grados 1 pulgada acero al carbón", "unidad": "pieza"},
    {"sku": "TUB-200", "descripcion": "Tubo cédula 40 2 pulgadas tramo de 6 metros", "unidad": "tramo"},
    {"sku": "BRI-200", "descripcion": "Brida slip-on 2 pulgadas 150 libras", "unidad": "pieza"},
    {"sku": "MAN-050", "descripcion": "Manómetro 0 a 160 psi carátula 2.5 pulgadas", "unidad": "pieza"},
    {"sku": "EMP-200", "descripcion": "Empaque espirometálico 2 pulgadas", "unidad": "pieza"},
    {"sku": "TOR-058", "descripcion": "Juego de tornillo y tuerca 5/8 grado 5", "unidad": "juego"},
    {"sku": "VAL-300", "descripcion": "Válvula de bola 3 pulgadas acero inoxidable (descontinuada)", "unidad": "pieza", "descontinuado": True},
]

EXISTENCIAS = {"VAL-200": (340, 1), "VAL-100": (520, 1), "VAL-075": (90, 2), "COD-200": (1200, 1),
               "COD-100": (800, 1), "TUB-200": (60, 3), "BRI-200": (150, 2), "MAN-050": (45, 5),
               "EMP-200": (600, 1), "TOR-058": (2000, 1), "VAL-300": (0, 0)}

# Precios de lista en MXN, sin IVA. Cada cliente tiene una lista.
LISTAS = {
    "A": {"VAL-200": 825.0, "VAL-100": 410.0, "VAL-075": 290.0, "COD-200": 96.0, "COD-100": 48.0,
          "TUB-200": 1890.0, "BRI-200": 365.0, "MAN-050": 540.0, "EMP-200": 120.0, "TOR-058": 34.0},
    "B": {"VAL-200": 870.0, "VAL-100": 435.0, "VAL-075": 305.0, "COD-200": 101.0, "COD-100": 51.0,
          "TUB-200": 1990.0, "BRI-200": 385.0, "MAN-050": 565.0, "EMP-200": 126.0, "TOR-058": 36.0},
}

# RFC ficticios con formato válido (ejemplo).
CLIENTES = {
    "ABA010101AA1": {"id": "C001", "nombre": "Aceros del Bajío", "lista": "A"},
    "MOC020202BB2": {"id": "C002", "nombre": "Montajes de Occidente", "lista": "B"},
}

# Roles de ejemplo para la lección 6-3: qué puede hacer cada identidad.
ROLES = {
    "agente-cotizaciones": {"leer_catalogo", "leer_existencias", "leer_precios", "crear_cotizacion_pendiente"},
    "vendedor": {"leer_catalogo", "leer_existencias", "leer_precios", "aprobar_cotizaciones"},
}


class SinPermiso(PermissionError):
    pass


def exigir(identidad: str, permiso: str) -> None:
    if permiso not in ROLES.get(identidad, set()):
        raise SinPermiso(f"{identidad} no tiene el permiso {permiso}")


class _Catalogo:
    def buscar(self, texto: str, limite: int = 5) -> list[dict]:
        _falla_simulada()
        t = _norm(texto).strip()
        if not t:
            return []
        exacto = [p for p in PRODUCTOS if _norm(p["sku"]) == t]
        if exacto:
            return [dict(exacto[0])]
        palabras = [w for w in t.replace('"', " ").split() if len(w) > 1]
        puntaje = []
        for p in PRODUCTOS:
            d = _norm(p["descripcion"])
            n = sum(1 for w in palabras if w in d)
            if n:
                puntaje.append((n, p))
        puntaje.sort(key=lambda x: -x[0])
        return [dict(p) for _, p in puntaje[:limite]]

    def por_sku(self, sku: str) -> dict | None:
        return next((dict(p) for p in PRODUCTOS if p["sku"] == sku), None)


class _Almacen:
    def existencias(self, sku: str) -> dict:
        _falla_simulada()
        if sku not in EXISTENCIAS:
            return {"error": f"SKU {sku} no encontrado. Busca primero con buscar_producto."}
        disp, dias = EXISTENCIAS[sku]
        return {"sku": sku, "disponible": disp, "entrega_dias": dias}


class _Precios:
    def lista_de(self, rfc: str) -> dict[str, float] | None:
        c = CLIENTES.get(rfc)
        return LISTAS[c["lista"]] if c else None

    def precio(self, rfc: str, sku: str) -> dict:
        _falla_simulada()
        lista = self.lista_de(rfc)
        if lista is None:
            return {"error": "Cliente no encontrado: escalar a ventas"}
        if sku not in lista:
            return {"error": f"{sku} no tiene precio en la lista del cliente"}
        return {"sku": sku, "precio_unitario": lista[sku], "moneda": "MXN", "iva_incluido": False}


@dataclass
class _Cotizaciones:
    """Base de datos de cotizaciones en memoria."""
    registros: dict[str, dict] = field(default_factory=dict)

    def insertar(self, cotizacion: dict, estado: str, origen: str, identidad: str = "agente-cotizaciones") -> str:
        exigir(identidad, "crear_cotizacion_pendiente")
        if estado != "pendiente":
            raise SinPermiso("El agente solo puede crear cotizaciones pendientes")
        folio = f"COT-{len(self.registros) + 1:05d}"
        self.registros[folio] = {"folio": folio, "estado": estado, "origen": origen, **cotizacion}
        return folio

    def por_origen(self, origen: str) -> dict | None:
        return next((r for r in self.registros.values() if r["origen"] == origen), None)

    def pendientes(self) -> list[dict]:
        return [r for r in self.registros.values() if r["estado"] == "pendiente"]

    def aprobar(self, folio: str, por: str, cambios: dict | None = None) -> dict:
        exigir(por, "aprobar_cotizaciones")
        r = self.registros[folio]
        if cambios:
            r.setdefault("ediciones", []).append({"por": por, "cambios": cambios})
            r.update(cambios)
        r["estado"], r["aprobada_por"] = "aprobada", por
        return r


catalogo = _Catalogo()
almacen = _Almacen()
precios = _Precios()
cotizaciones = _Cotizaciones()
