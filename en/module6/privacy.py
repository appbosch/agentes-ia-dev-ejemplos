"""Lesson 6-4: mask personal data before logging or tracing."""
import re

PATTERNS = {
    "email": re.compile(r"[\w.+-]+@[\w-]+\.[\w.]+"),
    "phone": re.compile(r"(?:\+?52\s?)?(?:\d[\s-]?){10}"),
    "rfc": re.compile(r"\b[A-ZÑ&]{3,4}\d{6}[A-Z0-9]{3}\b"),
}


def mask(text: str) -> str:
    for name, pattern in PATTERNS.items():
        text = pattern.sub(f"[{name}]", text)
    return text
