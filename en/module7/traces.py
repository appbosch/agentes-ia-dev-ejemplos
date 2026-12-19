"""Lesson 7-4: business attributes in an OpenTelemetry trace."""
from opentelemetry import trace

from module6.privacy import mask

tracer = trace.get_tracer("quotes")


def process(email_id: str, text: str, run_agent):
    with tracer.start_as_current_span("quote") as span:
        span.set_attribute("email.id", email_id)
        span.set_attribute("input", mask(text)[:2000])  # never the original text
        result = run_agent(text)
        span.set_attribute("quote.number", result["number"])
        span.set_attribute("quote.total_mxn", result["total"])
        span.set_attribute("quote.needs_review", result["needs_review"])
        return result
