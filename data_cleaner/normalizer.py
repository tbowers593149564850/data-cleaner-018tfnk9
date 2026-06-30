"""Normalize and clean raw record values."""

from __future__ import annotations

import re
from datetime import datetime
from typing import Any


def strip_whitespace(value: str) -> str:
    """Collapse interior runs of whitespace and strip leading/trailing."""
    return re.sub(r"\s+", " ", value).strip()


def normalize_email(value: str) -> str:
    """Lower-case and strip an email address."""
    return value.strip().lower()


def normalize_phone(value: str) -> str:
    """Strip non-digit characters and return digits only.

    If the result has 10 digits, prepend ``"1"`` (US country code).
    """
    digits = re.sub(r"\D", "", value)
    if len(digits) == 10:
        digits = "1" + digits
    return digits


def normalize_date(value: str, *, output_fmt: str = "%Y-%m-%d") -> str:
    """Try several common date formats and return a canonical string.

    Supported input formats (tried in order):
    ``%Y-%m-%d``, ``%m/%d/%Y``, ``%d-%b-%Y``, ``%b %d, %Y``.

    Raises
    ------
    ValueError
        If none of the formats match.
    """
    formats = ["%Y-%m-%d", "%m/%d/%Y", "%d-%b-%Y", "%b %d, %Y"]
    cleaned = value.strip()
    for fmt in formats:
        try:
            return datetime.strptime(cleaned, fmt).strftime(output_fmt)
        except ValueError:
            continue
    raise ValueError(f"Unrecognised date format: {value!r}")


def normalize_name(value: str) -> str:
    """Title-case a name after stripping whitespace."""
    return strip_whitespace(value).title()


def to_float(value: Any) -> float | None:
    """Coerce to float; return ``None`` on failure."""
    if value is None:
        return None
    try:
        return float(value)
    except (ValueError, TypeError):
        return None


def normalize_record(
    record: dict[str, Any],
    *,
    field_normalizers: dict[str, str] | None = None,
) -> dict[str, Any]:
    """Apply per-field normalizers to *record* in-place and return it.

    *field_normalizers* maps field name to normalizer name
    (``"email"``, ``"phone"``, ``"date"``, ``"name"``, ``"strip"``, ``"float"``).
    Fields not in the map are left untouched.
    """
    if field_normalizers is None:
        return record

    dispatch = {
        "email": normalize_email,
        "phone": normalize_phone,
        "date": normalize_date,
        "name": normalize_name,
        "strip": strip_whitespace,
        "float": to_float,
    }

    for field, norm_name in field_normalizers.items():
        if field not in record:
            continue
        fn = dispatch.get(norm_name)
        if fn is None:
            raise ValueError(f"Unknown normalizer: {norm_name!r}")
        record[field] = fn(record[field])

    return record
