# AI agents for business: example code

Code for the **AI agent development for business** course from [Bosmart Courses](https://cursos.bosmart.app).
The whole course builds a single agent: the quotes agent of an industrial distributor in Guadalajara, Mexico
(company, people and figures are illustrative). Prices are in Mexican pesos (MXN) and customers are identified
by their RFC, the Mexican tax ID.

This `en/` folder is the English version: names, comments, messages and data in English.
The Spanish version is in the repository root.

## Requirements

- Python 3.11 or later
- A Gemini API key (modules 1 to 5) and a Google Cloud project with billing (modules 6 to 8)
- [Ollama](https://ollama.com) with an open model to run locally

## Getting started

```bash
git clone https://github.com/appbosch/agentes-ia-dev-ejemplos
cd agentes-ia-dev-ejemplos/en
python3 -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env               # and fill in GEMINI_API_KEY
ollama pull gemma3
python -m module1.hello
```

Run everything from the `en/` folder with `python -m folder.file`, so the modules
can find `mock_erp`.

## Structure

| Folder | Lesson | What's there |
| --- | --- | --- |
| `mock_erp/` | the whole course | Catalog, stock, prices per customer, quotes, roles and simulated failures |
| `module1/` | 1-4 | The same question to Gemini and to a local model |
| `module2/` | 2-1 to 2-4 | Function calling, the hand-coded loop, structured output and the `Model` layer (solution in `solutions/`) |
| `module3/` | 3-2, 3-3 | The agent in ADK and an MCP server for the catalog |
| `module4/` | 4-2, 4-3 | Indexing the commercial terms PDF and validating citations |
| `module5/` | 5-1 to 5-4 | Agent sequence, human approval, retries, webhook and queue |
| `module6/` | 6-2 to 6-4 | Layers against injection, hard limits, masking personal data and attack emails |
| `module7/` | 7-1 to 7-5 | Evalset, criteria, evaluation plan converter, traces, cost and CI workflow |
| `tests/` | 7-2 | Tool tests without a model |

## Tests without a model

```bash
pytest tests
```

## Versions

The versions in `requirements.txt` are pinned. Agent libraries change every few weeks:
update only with the evaluation passing. Reviewed on December 17, 2026.

## License

MIT (see `../LICENSE`). The course content belongs to Bosmart and isn't part of this license.
