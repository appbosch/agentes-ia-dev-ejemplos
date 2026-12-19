"""Lesson 7-5: cost per run from the tokens each response reports."""
import os


class BudgetExceeded(RuntimeError):
    pass


def prices() -> dict[str, float]:
    return {"input": float(os.environ["INPUT_PRICE"]), "output": float(os.environ["OUTPUT_PRICE"])}


def accumulate(usage: dict, response) -> None:
    m = response.usage_metadata
    usage["input"] = usage.get("input", 0) + (m.prompt_token_count or 0)
    usage["output"] = usage.get("output", 0) + (m.candidates_token_count or 0)


def cost_mxn(usage: dict, price_per_million: dict[str, float]) -> float:
    return sum(usage.get(k, 0) / 1_000_000 * price_per_million[k] for k in price_per_million)


def check_budget(usage: dict, price_per_million: dict[str, float], budget_mxn: float) -> None:
    if cost_mxn(usage, price_per_million) > budget_mxn:
        raise BudgetExceeded("Hand over to a person")
