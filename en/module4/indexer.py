"""Lesson 4-2: split by section, add metadata and create vectors.

Run:  python -m module4.indexer   (creates index.json)
"""
import json
import os
import re
from pathlib import Path

from dotenv import load_dotenv
from pypdf import PdfReader

HERE = Path(__file__).parent
PDF = HERE / "data" / "commercial-terms.pdf"


def text_from_pdf(path: Path) -> str:
    return "\n".join(p.extract_text() or "" for p in PdfReader(path).pages)


def split_by_section(text: str, document: str, effective_from: str) -> list[dict]:
    sections = re.split(r"\n(?=\d+\.\s)", text)  # "1. Discounts", "2. Terms"...
    return [{"id": f"{document}#{i}", "document": document, "effective_from": effective_from, "text": s.strip()}
            for i, s in enumerate(sections) if len(s.strip()) > 40]


if __name__ == "__main__":
    from google import genai

    load_dotenv()
    client = genai.Client()
    emb_model = os.environ["EMBEDDINGS_MODEL"]
    fragments = split_by_section(text_from_pdf(PDF), "commercial-terms-2026", "2026-01-01")
    emb = client.models.embed_content(model=emb_model, contents=[f["text"] for f in fragments])
    for f, e in zip(fragments, emb.embeddings):
        f["vector"] = e.values
    Path("index.json").write_text(json.dumps({"model": emb_model, "fragments": fragments}, ensure_ascii=False))
    print(f"{len(fragments)} fragments indexed with {emb_model}")
