"""Lesson 5-3: retries with increasing waits, and idempotency."""
import random
import time

from mock_erp import TemporaryError, quotes

TEMPORARY = (TimeoutError, ConnectionError, TemporaryError)


def with_retries(function, *args, attempts: int = 4, base_wait: float = 1.0, **kwargs):
    for i in range(attempts):
        try:
            return function(*args, **kwargs)
        except TEMPORARY:
            if i == attempts - 1:
                raise
            time.sleep(base_wait * (2 ** i) + random.random() * base_wait)


def record_quote_idempotent(quote: dict, email_id: str) -> str:
    existing = quotes.by_source(email_id)  # idempotency key
    if existing:
        return existing["number"]
    return quotes.insert(quote, status="pending", source=email_id)
