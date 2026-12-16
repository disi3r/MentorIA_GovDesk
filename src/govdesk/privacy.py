"""Redaction of personal data before anything is written to the audit log."""

from __future__ import annotations

import re

_PATTERNS = [
    (re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+"), "[correo]"),
    (re.compile(r"\b\d{3}-?\d{7}-?\d\b"), "[cédula]"),
    (re.compile(r"(?:\+?1[\s-]?)?\(?\b\d{3}\)?[\s-]?\d{3}[\s-]?\d{4}\b"), "[teléfono]"),
    (re.compile(r"\b\d{7,}\b"), "[número]"),
]


def redact(text: str) -> str:
    """Replace e-mails, ID numbers, phone numbers and long digit runs with placeholders."""
    for pattern, placeholder in _PATTERNS:
        text = pattern.sub(placeholder, text)
    return text
