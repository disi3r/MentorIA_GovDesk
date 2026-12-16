"""Procedure definitions: what the agent may start and what it must collect."""

from __future__ import annotations

import json
import re
from dataclasses import dataclass, field
from pathlib import Path

from .text import normalize, stem

_EMAIL = re.compile(r"^[\w.+-]+@[\w-]+(?:\.[\w-]+)+$")


@dataclass(frozen=True)
class Field:
    name: str
    prompt: str
    type: str = "text"
    choices: tuple[str, ...] = ()
    min_length: int = 1
    pii: bool = False


@dataclass(frozen=True)
class Procedure:
    id: str
    name: str
    legal_basis: str
    department: str
    fields: tuple[Field, ...]
    keywords: frozenset[str] = field(default_factory=frozenset)


class ValidationError(ValueError):
    """Raised with a citizen-facing message in Spanish."""


def load_procedures(path: Path) -> dict[str, Procedure]:
    procedures = {}
    for item in json.loads(path.read_text(encoding="utf-8")):
        fields = tuple(
            Field(
                name=f["name"],
                prompt=f["prompt"],
                type=f.get("type", "text"),
                choices=tuple(f.get("choices", ())),
                min_length=f.get("min_length", 1),
                pii=f.get("pii", False),
            )
            for f in item["fields"]
        )
        for f in fields:
            if f.type not in VALIDATORS:
                raise ValueError(f"{item['id']}.{f.name}: unknown field type {f.type!r}")
        procedures[item["id"]] = Procedure(
            id=item["id"],
            name=item["name"],
            legal_basis=item["legal_basis"],
            department=item["department"],
            fields=fields,
            keywords=frozenset(stem(normalize(k)) for k in item.get("keywords", ())),
        )
    return procedures


def _digits(value: str) -> str:
    return re.sub(r"\D", "", value)


def _text(value: str, spec: Field) -> str:
    value = " ".join(value.split())
    if len(value) < spec.min_length:
        raise ValidationError(f"Necesito un poco más de detalle (al menos {spec.min_length} caracteres).")
    return value


def _choice(value: str, spec: Field) -> str:
    wanted = normalize(value).strip()
    if wanted.isdigit() and 1 <= int(wanted) <= len(spec.choices):
        return spec.choices[int(wanted) - 1]
    for choice in spec.choices:
        if normalize(choice) == wanted:
            return choice
    matches = [c for c in spec.choices if wanted and (wanted in normalize(c) or normalize(c) in wanted)]
    if len(matches) == 1:
        return matches[0]
    raise ValidationError("Elija una de las opciones: " + ", ".join(spec.choices) + ".")


def _email(value: str, spec: Field) -> str:
    value = value.strip().lower()
    if not _EMAIL.match(value):
        raise ValidationError("Ese correo no parece válido. Ejemplo: nombre@dominio.com.")
    return value


def _phone(value: str, spec: Field) -> str:
    digits = _digits(value)
    if len(digits) == 11 and digits.startswith("1"):
        digits = digits[1:]
    if len(digits) != 10:
        raise ValidationError("El teléfono debe tener 10 dígitos, por ejemplo 809-555-0100.")
    return f"{digits[:3]}-{digits[3:6]}-{digits[6:]}"


def _contact(value: str, spec: Field) -> str:
    try:
        return _email(value, spec) if "@" in value else _phone(value, spec)
    except ValidationError:
        raise ValidationError("Indique un teléfono de 10 dígitos o un correo electrónico válido.") from None


def luhn_valid(digits: str) -> bool:
    total = 0
    for i, ch in enumerate(reversed(digits)):
        n = int(ch)
        if i % 2 == 1:
            n *= 2
            if n > 9:
                n -= 9
        total += n
    return total % 10 == 0


def _cedula_do(value: str, spec: Field) -> str:
    """Dominican cédula: 11 digits, the last one a Luhn check digit."""
    digits = _digits(value)
    if len(digits) != 11 or not luhn_valid(digits):
        raise ValidationError("Esa cédula no es válida. Debe tener 11 dígitos; revise que no falte ninguno.")
    return f"{digits[:3]}-{digits[3:10]}-{digits[10]}"


VALIDATORS = {
    "text": _text,
    "choice": _choice,
    "email": _email,
    "phone": _phone,
    "contact": _contact,
    "cedula_do": _cedula_do,
}


def validate(spec: Field, value: str) -> str:
    """Return the normalised value or raise ValidationError."""
    return VALIDATORS[spec.type](value, spec)
