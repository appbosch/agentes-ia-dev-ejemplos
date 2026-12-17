"""Lección 4-2: partir por sección, agregar metadatos y crear vectores.

Corre:  python -m modulo4.indexar   (crea indice.json)
"""
import json
import os
import re
from pathlib import Path

from dotenv import load_dotenv
from pypdf import PdfReader

AQUI = Path(__file__).parent
PDF = AQUI / "datos" / "condiciones-comerciales.pdf"


def texto_de_pdf(ruta: Path) -> str:
    return "\n".join(p.extract_text() or "" for p in PdfReader(ruta).pages)


def partir_por_seccion(texto: str, documento: str, vigencia: str) -> list[dict]:
    secciones = re.split(r"\n(?=\d+\.\s)", texto)  # "1. Descuentos", "2. Plazos"...
    return [{"id": f"{documento}#{i}", "documento": documento, "vigencia": vigencia, "texto": s.strip()}
            for i, s in enumerate(secciones) if len(s.strip()) > 40]


if __name__ == "__main__":
    from google import genai

    load_dotenv()
    cliente = genai.Client()
    modelo_emb = os.environ["MODELO_EMBEDDINGS"]
    fragmentos = partir_por_seccion(texto_de_pdf(PDF), "condiciones-comerciales-2026", "2026-01-01")
    emb = cliente.models.embed_content(model=modelo_emb, contents=[f["texto"] for f in fragmentos])
    for f, e in zip(fragmentos, emb.embeddings):
        f["vector"] = e.values
    Path("indice.json").write_text(json.dumps({"modelo": modelo_emb, "fragmentos": fragmentos}, ensure_ascii=False))
    print(f"{len(fragmentos)} fragmentos indexados con {modelo_emb}")
