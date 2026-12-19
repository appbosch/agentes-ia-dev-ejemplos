"""Lesson 2-3: structured output and business validations in code."""
from pydantic import BaseModel, Field


class LineItem(BaseModel):
    sku: str
    quantity: int = Field(gt=0)
    unit_price: float = Field(gt=0)


class Quote(BaseModel):
    customer: str
    line_items: list[LineItem]
    total: float
    needs_review: bool = False
    review_reason: str | None = None
    citations: list[str] = []


def total_is_correct(quote: Quote) -> bool:
    return abs(quote.total - sum(i.quantity * i.unit_price for i in quote.line_items)) < 0.01


if __name__ == "__main__":
    import os

    from dotenv import load_dotenv
    from google import genai
    from google.genai import types

    load_dotenv()
    client = genai.Client()
    final_config = types.GenerateContentConfig(
        system_instruction="Build the quote with the data you're given. Don't make up prices.",
        response_mime_type="application/json",
        response_schema=Quote,
    )
    data = "Customer Aceros del Bajío. 50 VAL-200 at $825.00 and 20 COD-200 at $96.00."
    r = client.models.generate_content(model=os.getenv("CLOUD_MODEL", "gemini-3.6-flash"), contents=data, config=final_config)
    quote: Quote = r.parsed
    print(quote.model_dump_json(indent=2))
    print("Total correct:", total_is_correct(quote))
