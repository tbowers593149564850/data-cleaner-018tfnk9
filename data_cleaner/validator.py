"""Validate records against configurable rules."""

from __future__ import annotations

import re
from typing import Any, Callable

# ---------------------------------------------------------------------------
# Individual field validators
# ---------------------------------------------------------------------------

EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[a-zA-Z]{2,}$")


def validate_required(value: Any) -> bool:
    """Return ``True`` if the value is non-empty."""
    if value is None:
        return False
    if isinstance(value, str) and not value.strip():
        return False
    return True


def validate_email(value: Any) -> bool:
    """Return ``True`` if *value* looks like a valid email address."""
    if not isinstance(value, str):
        return False
    return EMAIL_RE.match(value) is not None


def validate_phone_digits(value: Any) -> bool:
    """Return ``True`` if *value* is a string of 10 or 11 digits."""
    if not isinstance(value, str):
        return False
    return bool(re.fullmatch(r"\d{10,11}", value))


def validate_positive_number(value: Any) -> bool:
    """Return ``True`` if *value* is a positive number."""
    try:
        return float(value) > 0
    except (TypeError, ValueError):
        return False


def validate_in_set(allowed: set[str]) -> Callable[[Any], bool]:
    """Return a validator that checks membership in *allowed*."""

    def _check(value: Any) -> bool:
        return str(value) in allowed

    return _check


def validate_max_length(max_len: int) -> Callable[[Any], bool]:
    """Return a validator that checks string length <= *max_len*."""

    def _check(value: Any) -> bool:
        return isinstance(value, str) and len(value) <= max_len

    return _check


def validate_min_value(min_val: float) -> Callable[[Any], bool]:
    """Return a validator ensuring numeric value >= *min_val*."""

    def _check(value: Any) -> bool:
        try:
            return float(value) >= min_val
        except (TypeError, ValueError):
            return False

    return _check


# ---------------------------------------------------------------------------
# Record-level validation
# ---------------------------------------------------------------------------

ValidationResult = dict[str, list[str]]


def validate_record(
    record: dict[str, Any],
    rules: dict[str, list[Callable[[Any], bool]]],
    *,
    rule_names: dict[str, list[str]] | None = None,
) -> ValidationResult:
    """Validate *record* against *rules*.

    Parameters
    ----------
    record : dict
        A single data record.
    rules : dict
        Maps field name to a list of validator callables.
    rule_names : dict | None
        Optional parallel structure mapping field name to human-readable
        rule descriptions (same length as the corresponding *rules* list).

    Returns
    -------
    dict[str, list[str]]
        Maps field name to a list of failure descriptions (empty list means
        the field passed all rules).
    """
    errors: ValidationResult = {}
    for field, validators in rules.items():
        field_errors: list[str] = []
        names = (rule_names or {}).get(field, [])
        value = record.get(field)
        for idx, validator in enumerate(validators):
            if not validator(value):
                label = names[idx] if idx < len(names) else f"rule_{idx}"
                field_errors.append(label)
        errors[field] = field_errors
    return errors


def is_valid(result: ValidationResult) -> bool:
    """Return ``True`` when no validation errors exist."""
    return all(len(errs) == 0 for errs in result.values())


def collect_errors(results: list[ValidationResult]) -> list[tuple[int, str, str]]:
    """Flatten a list of validation results into ``(row_index, field, error)`` tuples."""
    out: list[tuple[int, str, str]] = []
    for idx, result in enumerate(results):
        for field, errs in result.items():
            for err in errs:
                out.append((idx, field, err))
    return out
