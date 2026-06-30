"""Tests for data_cleaner.reporter."""

from __future__ import annotations

import json

from data_cleaner.reporter import (
    field_distribution,
    render_json_report,
    render_text_report,
    summary_stats,
    validation_report,
)

# ---- summary_stats ----------------------------------------------------------


class TestSummaryStats:
    def test_empty_records(self):
        result = summary_stats([])
        assert result == {"total_records": 0, "fields": [], "completeness": {}}

    def test_basic(self):
        records = [
            {"name": "Alice", "age": "30"},
            {"name": "Bob", "age": ""},
        ]
        result = summary_stats(records)
        assert result["total_records"] == 2
        assert result["fields"] == ["age", "name"]
        assert result["completeness"]["name"] == 1.0
        assert result["completeness"]["age"] == 0.5

    def test_none_values_not_counted(self):
        records = [{"a": None}, {"a": "ok"}]
        result = summary_stats(records)
        assert result["completeness"]["a"] == 0.5

    def test_heterogeneous_fields(self):
        records = [{"a": "1"}, {"b": "2"}]
        result = summary_stats(records)
        assert set(result["fields"]) == {"a", "b"}
        assert result["completeness"]["a"] == 0.5
        assert result["completeness"]["b"] == 0.5


# ---- validation_report ------------------------------------------------------


class TestValidationReport:
    def test_empty(self):
        result = validation_report([])
        assert result["total"] == 0
        assert result["valid"] == 0
        assert result["error_rate"] == 0.0

    def test_all_valid(self):
        results = [{"a": []}, {"a": []}]
        report = validation_report(results)
        assert report["total"] == 2
        assert report["valid"] == 2
        assert report["invalid"] == 0
        assert report["error_rate"] == 0.0

    def test_all_invalid(self):
        results = [{"a": ["err"]}, {"a": ["err"]}]
        report = validation_report(results)
        assert report["invalid"] == 2
        assert report["error_rate"] == 1.0
        assert report["error_counts"]["a:err"] == 2

    def test_mixed(self):
        results = [
            {"a": [], "b": ["r1"]},
            {"a": ["r2"], "b": []},
        ]
        report = validation_report(results)
        assert report["total"] == 2
        assert report["valid"] == 0
        assert report["invalid"] == 2
        assert "b:r1" in report["error_counts"]
        assert "a:r2" in report["error_counts"]

    def test_error_rate_precision(self):
        results = [{"a": []}] * 3 + [{"a": ["err"]}]
        report = validation_report(results)
        assert report["error_rate"] == 0.25


# ---- field_distribution -----------------------------------------------------


class TestFieldDistribution:
    def test_basic(self):
        records = [{"c": "a"}, {"c": "b"}, {"c": "a"}]
        dist = field_distribution(records, "c")
        assert dist["a"] == 2
        assert dist["b"] == 1

    def test_missing_field(self):
        records = [{"x": "1"}, {}]
        dist = field_distribution(records, "x")
        assert dist == {"1": 1}

    def test_none_values_excluded(self):
        records = [{"x": None}, {"x": "a"}]
        dist = field_distribution(records, "x")
        assert dist == {"a": 1}

    def test_empty_records(self):
        assert field_distribution([], "x") == {}


# ---- render_text_report -----------------------------------------------------


class TestRenderTextReport:
    def test_basic_rendering(self):
        report = {
            "total": 10,
            "valid": 8,
            "invalid": 2,
            "error_rate": 0.2,
            "error_counts": {"email:format": 2},
        }
        text = render_text_report(report)
        assert "Total records : 10" in text
        assert "Valid         : 8" in text
        assert "Invalid       : 2" in text
        assert "email:format: 2" in text

    def test_no_errors(self):
        report = {
            "total": 5,
            "valid": 5,
            "invalid": 0,
            "error_rate": 0.0,
            "error_counts": {},
        }
        text = render_text_report(report)
        assert "Errors:" not in text

    def test_missing_keys_show_na(self):
        text = render_text_report({})
        assert "N/A" in text


# ---- render_json_report -----------------------------------------------------


class TestRenderJsonReport:
    def test_valid_json(self):
        report = {"total": 1, "valid": 1}
        result = render_json_report(report)
        parsed = json.loads(result)
        assert parsed == report

    def test_custom_indent(self):
        result = render_json_report({"a": 1}, indent=4)
        assert "    " in result
