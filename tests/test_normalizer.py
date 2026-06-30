"""Tests for data_cleaner.normalizer."""

from __future__ import annotations

import pytest

from data_cleaner.normalizer import (
    normalize_date,
    normalize_email,
    normalize_name,
    normalize_phone,
    normalize_record,
    strip_whitespace,
    to_float,
)


class TestStripWhitespace:
    def test_leading_trailing(self):
        assert strip_whitespace("  hello  ") == "hello"

    def test_interior_collapse(self):
        assert strip_whitespace("hello   world") == "hello world"

    def test_tabs_and_newlines(self):
        assert strip_whitespace("a\t\nb") == "a b"

    def test_empty_string(self):
        assert strip_whitespace("") == ""

    def test_only_whitespace(self):
        assert strip_whitespace("   ") == ""


class TestNormalizeEmail:
    def test_lowercase_and_strip(self):
        assert normalize_email("  Alice@Example.COM  ") == "alice@example.com"

    def test_already_normal(self):
        assert normalize_email("a@b.com") == "a@b.com"


class TestNormalizePhone:
    def test_strip_non_digits(self):
        assert normalize_phone("(555) 123-4567") == "15551234567"

    def test_ten_digits_prepend_one(self):
        assert normalize_phone("5551234567") == "15551234567"

    def test_eleven_digits_unchanged(self):
        assert normalize_phone("15551234567") == "15551234567"

    def test_international_number(self):
        assert normalize_phone("+44 20 7946 0958") == "442079460958"


class TestNormalizeDate:
    def test_iso_format(self):
        assert normalize_date("2024-01-15") == "2024-01-15"

    def test_us_format(self):
        assert normalize_date("01/15/2024") == "2024-01-15"

    def test_dmy_abbrev(self):
        assert normalize_date("15-Jan-2024") == "2024-01-15"

    def test_month_day_year(self):
        assert normalize_date("Jan 15, 2024") == "2024-01-15"

    def test_custom_output_format(self):
        assert normalize_date("2024-01-15", output_fmt="%d/%m/%Y") == "15/01/2024"

    def test_unrecognised_format(self):
        with pytest.raises(ValueError, match="Unrecognised date format"):
            normalize_date("15.01.2024")

    def test_leading_trailing_whitespace(self):
        assert normalize_date("  2024-01-15  ") == "2024-01-15"


class TestNormalizeName:
    def test_title_case(self):
        assert normalize_name("alice smith") == "Alice Smith"

    def test_whitespace_collapse(self):
        assert normalize_name("  alice   smith  ") == "Alice Smith"

    def test_already_title(self):
        assert normalize_name("Alice") == "Alice"

    def test_all_upper(self):
        assert normalize_name("ALICE SMITH") == "Alice Smith"


class TestToFloat:
    def test_integer_string(self):
        assert to_float("42") == 42.0

    def test_float_string(self):
        assert to_float("3.14") == 3.14

    def test_integer(self):
        assert to_float(7) == 7.0

    def test_none_returns_none(self):
        assert to_float(None) is None

    def test_non_numeric_string(self):
        assert to_float("abc") is None

    def test_empty_string(self):
        assert to_float("") is None

    def test_list_returns_none(self):
        assert to_float([1, 2]) is None


class TestNormalizeRecord:
    def test_no_normalizers_returns_unchanged(self):
        rec = {"a": "1"}
        assert normalize_record(rec) is rec

    def test_apply_email_normalizer(self):
        rec = {"email": "  FOO@BAR.COM  "}
        result = normalize_record(rec, field_normalizers={"email": "email"})
        assert result["email"] == "foo@bar.com"

    def test_apply_phone_normalizer(self):
        rec = {"phone": "(555) 123-4567"}
        result = normalize_record(rec, field_normalizers={"phone": "phone"})
        assert result["phone"] == "15551234567"

    def test_apply_date_normalizer(self):
        rec = {"dob": "01/15/2024"}
        result = normalize_record(rec, field_normalizers={"dob": "date"})
        assert result["dob"] == "2024-01-15"

    def test_apply_name_normalizer(self):
        rec = {"name": "alice smith"}
        result = normalize_record(rec, field_normalizers={"name": "name"})
        assert result["name"] == "Alice Smith"

    def test_apply_strip_normalizer(self):
        rec = {"note": "  hello  world  "}
        result = normalize_record(rec, field_normalizers={"note": "strip"})
        assert result["note"] == "hello world"

    def test_apply_float_normalizer(self):
        rec = {"amount": "3.14"}
        result = normalize_record(rec, field_normalizers={"amount": "float"})
        assert result["amount"] == 3.14

    def test_missing_field_skipped(self):
        rec = {"a": "1"}
        result = normalize_record(rec, field_normalizers={"missing": "email"})
        assert result == {"a": "1"}

    def test_unknown_normalizer_raises(self):
        rec = {"a": "1"}
        with pytest.raises(ValueError, match="Unknown normalizer"):
            normalize_record(rec, field_normalizers={"a": "nope"})

    def test_multiple_normalizers(self):
        rec = {"email": "  FOO@BAR.COM  ", "phone": "(555) 123-4567"}
        result = normalize_record(
            rec,
            field_normalizers={"email": "email", "phone": "phone"},
        )
        assert result["email"] == "foo@bar.com"
        assert result["phone"] == "15551234567"
