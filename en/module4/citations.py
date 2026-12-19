"""Lesson 4-3: search as a tool and citation validation."""
import json
from datetime import date
from pathlib import Path

import numpy as np


class Index:
    def __init__(self, path: str = "index.json", embedder=None):
        data = json.loads(Path(path).read_text())
        self.model, self.fragments = data["model"], data["fragments"]
        self.embedder = embedder  # function text -> vector (the same model used for indexing)

    def search(self, question: str, k: int = 4, effective_on: str | None = None) -> list[dict]:
        q = np.array(self.embedder(question))
        candidates = [f for f in self.fragments if not effective_on or f["effective_from"] <= effective_on]
        def sim(f):
            v = np.array(f["vector"])
            return float(q @ v / (np.linalg.norm(q) * np.linalg.norm(v)))
        return sorted(candidates, key=sim, reverse=True)[:k]


class RunLog:
    def __init__(self):
        self.seen_fragments: set[str] = set()


def make_search_policy(index: Index, log: RunLog):
    def search_policy(question: str) -> list[dict]:
        """Searches the current commercial terms. Returns fragments with an id.
        Cite the id of every fragment you use in your answer."""
        results = index.search(question, k=4, effective_on=date.today().isoformat())
        log.seen_fragments.update(r["id"] for r in results)
        return [{"id": r["id"], "text": r["text"]} for r in results]
    return search_policy


def validate_citations(citations: list[str], seen: set[str]) -> list[str]:
    """Returns the citations that didn't come from the search (made up)."""
    return [c for c in citations if c not in seen]
