"""Lección 6-4: enmascarar datos personales antes de registrar o trazar."""
import re

PATRONES = {
    "correo": re.compile(r"[\w.+-]+@[\w-]+\.[\w.]+"),
    "telefono": re.compile(r"(?:\+?52\s?)?(?:\d[\s-]?){10}"),
    "rfc": re.compile(r"\b[A-ZÑ&]{3,4}\d{6}[A-Z0-9]{3}\b"),
}


def enmascarar(texto: str) -> str:
    for nombre, patron in PATRONES.items():
        texto = patron.sub(f"[{nombre}]", texto)
    return texto
