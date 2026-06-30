"""Generate summary reports from validation results."""

from __future__ import annotations

import json
from collections import Counter
from typing import Any

from data_cleaner.validator import ValidationResult, is_valid


def summary_stats(records: list[dict[str, Any]]) -> dict[str, Any]:
    """Return basic statistics about the dataset.

    Keys returned:
    * ``total_records`` -- number of records
    * ``fields`` -- sorted list of unique field names across all records
    * ``completeness`` -- dict mapping field name to fraction of records
      where the field is present and non-empty
    """
    if not records:
        return {"total_records": 0, "fields": [], "completeness": {}}

    all_fields: set[str] = set()
    for rec in records:
        all_fields.update(rec.keys())

    fields = sorted(all_fields)
    total = len(records)

    completeness: dict[str, float] = {}
    for f in fields:
        present = sum(
            1 for rec in records if f in rec and rec[f] is not None and str(rec[f]).strip() != ""
        )
        completeness[f] = round(present / total, 4)

    return {
        "total_records": total,
        "fields": fields,
        "completeness": completeness,
    }


def validation_report(results: list[ValidationResult]) -> dict[str, Any]:
    """Summarise a list of per-record validation results.

    Keys returned:
    * ``total`` -- number of records validated
    * ``valid`` -- count of fully-valid records
    * ``invalid`` -- count of records with at least one error
    * ``error_counts`` -- dict mapping ``"field:rule"`` to occurrence count
    * ``error_rate`` -- fraction of invalid records (0.0 – 1.0)
    """
    total = len(results)
    if total == 0:
        return {
            "total": 0,
            "valid": 0,
            "invalid": 0,
            "error_counts": {},
            "error_rate": 0.0,
        }

    valid_count = sum(1 for r in results if is_valid(r))
    invalid_count = total - valid_count

    counter: Counter[str] = Counter()
    for result in results:
        for field, errs in result.items():
            for err in errs:
                counter[f"{field}:{err}"] += 1

    return {
        "total": total,
        "valid": valid_count,
        "invalid": invalid_count,
        "error_counts": dict(counter.most_common()),
        "error_rate": round(invalid_count / total, 4),
    }


def field_distribution(records: list[dict[str, Any]], field: str) -> dict[str, int]:
    """Count occurrences of each distinct value in *field*."""
    counter: Counter[str] = Counter()
    for rec in records:
        val = rec.get(field)
        if val is not None:
            counter[str(val)] += 1
    return dict(counter.most_common())


def render_text_report(report: dict[str, Any]) -> str:
    """Render a validation report dict as a human-readable text block."""
    lines: list[str] = []
    lines.append(f"Total records : {report.get('total', 'N/A')}")
    lines.append(f"Valid         : {report.get('valid', 'N/A')}")
    lines.append(f"Invalid       : {report.get('invalid', 'N/A')}")
    lines.append(f"Error rate    : {report.get('error_rate', 'N/A')}")

    error_counts = report.get("error_counts", {})
    if error_counts:
        lines.append("")
        lines.append("Errors:")
        for key, count in error_counts.items():
            lines.append(f"  {key}: {count}")

    return "\n".join(lines)


def render_json_report(report: dict[str, Any], *, indent: int = 2) -> str:
    """Render a report dict as a JSON string."""
    return json.dumps(report, indent=indent)
