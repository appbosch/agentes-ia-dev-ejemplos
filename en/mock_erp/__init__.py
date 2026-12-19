"""Mock ERP of an industrial distributor (illustrative data).

Replaces the real ERP in every exercise of the course. Nothing is saved to disk:
every process starts with the same data.

Environment variables:
    ERP_FAILURES   Probability (0 to 1) that a lookup fails with a temporary error (lesson 5-3).
"""
from __future__ import annotations

import os
import random
import unicodedata
from dataclasses import dataclass, field


class TemporaryError(ConnectionError):
    """Temporary ERP failure: it can be retried."""


def _simulated_failure() -> None:
    prob = float(os.getenv("ERP_FAILURES", "0") or 0)
    if prob and random.random() < prob:
        raise TemporaryError("The ERP didn't respond in time")


def _norm(s: str) -> str:
    s = unicodedata.normalize("NFD", s.lower())
    return "".join(c for c in s if unicodedata.category(c) != "Mn")


PRODUCTS = [
    {"sku": "VAL-200", "description": "Ball valve 2 inch stainless steel", "unit": "piece"},
    {"sku": "VAL-100", "description": "Ball valve 1 inch stainless steel", "unit": "piece"},
    {"sku": "VAL-075", "description": "Gate valve 3/4 inch bronze", "unit": "piece"},
    {"sku": "COD-200", "description": "Elbow 90 degree 2 inch carbon steel", "unit": "piece"},
    {"sku": "COD-100", "description": "Elbow 90 degree 1 inch carbon steel", "unit": "piece"},
    {"sku": "TUB-200", "description": "Pipe schedule 40 2 inch 6 meter length", "unit": "length"},
    {"sku": "BRI-200", "description": "Slip-on flange 2 inch 150 pound", "unit": "piece"},
    {"sku": "MAN-050", "description": "Pressure gauge 0 to 160 psi 2.5 inch dial", "unit": "piece"},
    {"sku": "EMP-200", "description": "Spiral wound gasket 2 inch", "unit": "piece"},
    {"sku": "TOR-058", "description": "Bolt and nut set 5/8 grade 5", "unit": "set"},
    {"sku": "VAL-300", "description": "Ball valve 3 inch stainless steel (discontinued)", "unit": "piece", "discontinued": True},
]

STOCK = {"VAL-200": (340, 1), "VAL-100": (520, 1), "VAL-075": (90, 2), "COD-200": (1200, 1),
         "COD-100": (800, 1), "TUB-200": (60, 3), "BRI-200": (150, 2), "MAN-050": (45, 5),
         "EMP-200": (600, 1), "TOR-058": (2000, 1), "VAL-300": (0, 0)}

# List prices in MXN, before VAT. Each customer has one list.
PRICE_LISTS = {
    "A": {"VAL-200": 825.0, "VAL-100": 410.0, "VAL-075": 290.0, "COD-200": 96.0, "COD-100": 48.0,
          "TUB-200": 1890.0, "BRI-200": 365.0, "MAN-050": 540.0, "EMP-200": 120.0, "TOR-058": 34.0},
    "B": {"VAL-200": 870.0, "VAL-100": 435.0, "VAL-075": 305.0, "COD-200": 101.0, "COD-100": 51.0,
          "TUB-200": 1990.0, "BRI-200": 385.0, "MAN-050": 565.0, "EMP-200": 126.0, "TOR-058": 36.0},
}

# Fictitious RFCs (Mexican tax IDs) with a valid format (example).
CUSTOMERS = {
    "ABA010101AA1": {"id": "C001", "name": "Aceros del Bajío", "list": "A"},
    "MOC020202BB2": {"id": "C002", "name": "Montajes de Occidente", "list": "B"},
}

# Example roles for lesson 6-3: what each identity can do.
ROLES = {
    "quotes-agent": {"read_catalog", "read_stock", "read_prices", "create_pending_quote"},
    "salesperson": {"read_catalog", "read_stock", "read_prices", "approve_quotes"},
}


class NoPermission(PermissionError):
    pass


def require(identity: str, permission: str) -> None:
    if permission not in ROLES.get(identity, set()):
        raise NoPermission(f"{identity} doesn't have the {permission} permission")


class _Catalog:
    def search(self, text: str, limit: int = 5) -> list[dict]:
        _simulated_failure()
        t = _norm(text).strip()
        if not t:
            return []
        exact = [p for p in PRODUCTS if _norm(p["sku"]) == t]
        if exact:
            return [dict(exact[0])]
        words = [w for w in t.replace('"', " ").split() if len(w) > 1]
        scores = []
        for p in PRODUCTS:
            d = _norm(p["description"])
            n = sum(1 for w in words if w in d)
            if n:
                scores.append((n, p))
        scores.sort(key=lambda x: -x[0])
        return [dict(p) for _, p in scores[:limit]]

    def by_sku(self, sku: str) -> dict | None:
        return next((dict(p) for p in PRODUCTS if p["sku"] == sku), None)


class _Warehouse:
    def stock(self, sku: str) -> dict:
        _simulated_failure()
        if sku not in STOCK:
            return {"error": f"SKU {sku} not found. Search first with search_product."}
        available, days = STOCK[sku]
        return {"sku": sku, "available": available, "delivery_days": days}


class _Prices:
    def list_for(self, rfc: str) -> dict[str, float] | None:
        c = CUSTOMERS.get(rfc)
        return PRICE_LISTS[c["list"]] if c else None

    def price(self, rfc: str, sku: str) -> dict:
        _simulated_failure()
        price_list = self.list_for(rfc)
        if price_list is None:
            return {"error": "Customer not found: escalate to sales"}
        if sku not in price_list:
            return {"error": f"{sku} has no price in the customer's list"}
        return {"sku": sku, "unit_price": price_list[sku], "currency": "MXN", "vat_included": False}


@dataclass
class _Quotes:
    """In-memory quotes database."""
    records: dict[str, dict] = field(default_factory=dict)

    def insert(self, quote: dict, status: str, source: str, identity: str = "quotes-agent") -> str:
        require(identity, "create_pending_quote")
        if status != "pending":
            raise NoPermission("The agent can only create pending quotes")
        number = f"QUO-{len(self.records) + 1:05d}"
        self.records[number] = {"number": number, "status": status, "source": source, **quote}
        return number

    def by_source(self, source: str) -> dict | None:
        return next((r for r in self.records.values() if r["source"] == source), None)

    def pending(self) -> list[dict]:
        return [r for r in self.records.values() if r["status"] == "pending"]

    def approve(self, number: str, by: str, changes: dict | None = None) -> dict:
        require(by, "approve_quotes")
        r = self.records[number]
        if changes:
            r.setdefault("edits", []).append({"by": by, "changes": changes})
            r.update(changes)
        r["status"], r["approved_by"] = "approved", by
        return r


catalog = _Catalog()
warehouse = _Warehouse()
prices = _Prices()
quotes = _Quotes()
