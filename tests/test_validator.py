"""Tests for data_cleaner.validator."""

from __future__ import annotations

from data_cleaner.validator import (
    collect_errors,
    is_valid,
    validate_email,
    validate_in_set,
    validate_max_length,
    validate_min_value,
    validate_phone_digits,
    validate_positive_number,
    validate_record,
    validate_required,
)

# ---- Individual validators --------------------------------------------------


class TestValidateRequired:
    def test_present_string(self):
        assert validate_required("hello") is True

    def test_empty_string(self):
        assert validate_required("") is False

    def test_whitespace_only(self):
        assert validate_required("   ") is False

    def test_none(self):
        assert validate_required(None) is False

    def test_zero_is_truthy(self):
        assert validate_required(0) is True

    def test_list(self):
        assert validate_required([1]) is True


class TestValidateEmail:
    def test_valid(self):
        assert validate_email("user@example.com") is True

    def test_missing_at(self):
        assert validate_email("userexample.com") is False

    def test_missing_domain(self):
        assert validate_email("user@") is False

    def test_short_tld(self):
        assert validate_email("user@example.c") is False

    def test_spaces(self):
        assert validate_email("user @example.com") is False

    def test_non_string(self):
        assert validate_email(123) is False

    def test_none(self):
        assert validate_email(None) is False


class TestValidatePhoneDigits:
    def test_ten_digits(self):
        assert validate_phone_digits("5551234567") is True

    def test_eleven_digits(self):
        assert validate_phone_digits("15551234567") is True

    def test_too_short(self):
        assert validate_phone_digits("12345") is False

    def test_too_long(self):
        assert validate_phone_digits("123456789012") is False

    def test_with_non_digits(self):
        assert validate_phone_digits("555-123-4567") is False

    def test_non_string(self):
        assert validate_phone_digits(5551234567) is False


class TestValidatePositiveNumber:
    def test_positive_int(self):
        assert validate_positive_number(5) is True

    def test_positive_float(self):
        assert validate_positive_number(0.1) is True

    def test_zero(self):
        assert validate_positive_number(0) is False

    def test_negative(self):
        assert validate_positive_number(-1) is False

    def test_string_number(self):
        assert validate_positive_number("10") is True

    def test_non_numeric(self):
        assert validate_positive_number("abc") is False

    def test_none(self):
        assert validate_positive_number(None) is False


class TestValidateInSet:
    def test_member(self):
        check = validate_in_set({"a", "b", "c"})
        assert check("a") is True

    def test_non_member(self):
        check = validate_in_set({"a", "b"})
        assert check("z") is False

    def test_coerces_to_str(self):
        check = validate_in_set({"1", "2"})
        assert check(1) is True


class TestValidateMaxLength:
    def test_within_limit(self):
        check = validate_max_length(5)
        assert check("abc") is True

    def test_at_limit(self):
        check = validate_max_length(3)
        assert check("abc") is True

    def test_over_limit(self):
        check = validate_max_length(2)
        assert check("abc") is False

    def test_non_string(self):
        check = validate_max_length(5)
        assert check(123) is False


class TestValidateMinValue:
    def test_above(self):
        check = validate_min_value(10)
        assert check(15) is True

    def test_equal(self):
        check = validate_min_value(10)
        assert check(10) is True

    def test_below(self):
        check = validate_min_value(10)
        assert check(5) is False

    def test_string_number(self):
        check = validate_min_value(0)
        assert check("5") is True

    def test_non_numeric(self):
        check = validate_min_value(0)
        assert check("abc") is False


# ---- Record-level validation ------------------------------------------------


class TestValidateRecord:
    def test_all_pass(self):
        rules = {"name": [validate_required]}
        result = validate_record({"name": "Alice"}, rules)
        assert result == {"name": []}

    def test_failure(self):
        rules = {"name": [validate_required]}
        result = validate_record({"name": ""}, rules)
        assert result == {"name": ["rule_0"]}

    def test_with_rule_names(self):
        rules = {"email": [validate_required, validate_email]}
        names = {"email": ["required", "email_format"]}
        result = validate_record({"email": ""}, rules, rule_names=names)
        assert "required" in result["email"]
        assert "email_format" in result["email"]

    def test_missing_field(self):
        rules = {"age": [validate_required]}
        result = validate_record({}, rules)
        assert result["age"] == ["rule_0"]

    def test_multiple_fields(self):
        rules = {
            "name": [validate_required],
            "email": [validate_email],
        }
        result = validate_record({"name": "Alice", "email": "bad"}, rules)
        assert result["name"] == []
        assert len(result["email"]) == 1


class TestIsValid:
    def test_valid(self):
        assert is_valid({"a": [], "b": []}) is True

    def test_invalid(self):
        assert is_valid({"a": ["err"]}) is False

    def test_empty(self):
        assert is_valid({}) is True


class TestCollectErrors:
    def test_no_errors(self):
        assert collect_errors([{"a": []}]) == []

    def test_some_errors(self):
        results = [{"a": ["rule_0"]}, {"b": ["rule_1"]}]
        errors = collect_errors(results)
        assert len(errors) == 2
        assert errors[0] == (0, "a", "rule_0")
        assert errors[1] == (1, "b", "rule_1")

    def test_empty_list(self):
        assert collect_errors([]) == []

    def test_multiple_errors_same_field(self):
        results = [{"a": ["r1", "r2"]}]
        errors = collect_errors(results)
        assert len(errors) == 2
