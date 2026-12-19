# Agentes de IA para empresas: código de ejemplo

Código del curso **Desarrollo de agentes de IA para empresas** de [Bosmart Cursos](https://cursos.bosmart.app).
Todo el curso construye un solo agente: el agente de cotizaciones de una distribuidora industrial
(empresa, personas y cifras ilustrativas).

**English version:** the [`en/`](en/) folder has the same code with names, comments, messages and data in English, for the English edition of the course.

## Requisitos

- Python 3.11 o superior
- Una llave de la Gemini API (módulos 1 a 5) y un proyecto de Google Cloud con facturación (módulos 6 a 8)
- [Ollama](https://ollama.com) con un modelo abierto para correr en local

## Empezar

```bash
python3 -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.ejemplo .env               # y llena GEMINI_API_KEY
ollama pull gemma3
python -m modulo1.hola
```

Corre todo desde la raíz del repositorio con `python -m carpeta.archivo`, para que los módulos
encuentren `erp_simulado`.

## Estructura

| Carpeta | Lección | Qué hay |
| --- | --- | --- |
| `erp_simulado/` | todo el curso | Catálogo, existencias, precios por cliente, cotizaciones, roles y fallas simuladas |
| `modulo1/` | 1-4 | La misma pregunta a Gemini y a un modelo local |
| `modulo2/` | 2-1 a 2-4 | Function calling, el ciclo a mano, salida estructurada y la capa `Modelo` (solución en `soluciones/`) |
| `modulo3/` | 3-2, 3-3 | El agente en ADK y un servidor MCP del catálogo |
| `modulo4/` | 4-2, 4-3 | Indexar el PDF de condiciones comerciales y validar citas |
| `modulo5/` | 5-1 a 5-4 | Secuencia de agentes, aprobación humana, reintentos, webhook y cola |
| `modulo6/` | 6-2 a 6-4 | Capas contra inyección, límites duros, enmascarar datos personales y correos de ataque |
| `modulo7/` | 7-1 a 7-5 | Evalset, criterios, convertidor del plan de evaluación, trazas, costo y flujo de CI |
| `tests/` | 7-2 | Pruebas de herramientas sin modelo |

## Pruebas sin modelo

```bash
pytest tests
```

## Versiones

Las versiones de `requirements.txt` están fijas. Las bibliotecas de agentes cambian cada pocas semanas:
actualiza solo con la evaluación en verde. Revisado el 17 de diciembre de 2026.

## Licencia

MIT. El contenido del curso es de Bosmart y no forma parte de esta licencia.
