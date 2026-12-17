"""Lección 7-1: convierte las líneas del Plan de evaluación (herramienta del curso) a un evalset de ADK.

Formato de cada línea:  tipo | entrada | herramientas en orden | resultado esperado
Uso:  python -m modulo7.convertir_plan plan.txt > modulo7/cotizaciones.evalset.json
"""
import json
import re
import sys


def convertir(lineas: list[str], eval_set_id: str = "cotizaciones_base") -> dict:
    casos = []
    for i, linea in enumerate(l for l in lineas if l.strip()):
        partes = [p.strip() for p in linea.split("|")]
        if len(partes) < 4:
            continue
        tipo, entrada, herramientas, esperado = partes[:4]
        usos = [{"name": h.strip()} for h in herramientas.split(",") if h.strip() and h.strip().lower() != "ninguna"]
        casos.append({
            "eval_id": f"{i + 1:02d}_{re.sub(r'[^a-z]', '', tipo.lower())}",
            "conversation": [{
                "invocation_id": f"inv-{i + 1:02d}",
                "user_content": {"role": "user", "parts": [{"text": entrada}]},
                "final_response": {"role": "model", "parts": [{"text": esperado}]},
                "intermediate_data": {"tool_uses": usos},
            }],
        })
    return {"eval_set_id": eval_set_id, "eval_cases": casos}


if __name__ == "__main__":
    print(json.dumps(convertir(open(sys.argv[1], encoding="utf-8").read().splitlines()), ensure_ascii=False, indent=2))
