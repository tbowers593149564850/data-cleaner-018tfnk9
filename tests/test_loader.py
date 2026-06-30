"""Tests for data_cleaner.loader."""

from __future__ import annotations

import json
import os
import tempfile

import pytest

from data_cleaner.loader import (
    detect_format,
    load_csv,
    load_file,
    load_json,
)


@pytest.fixture()
def tmp_dir():
    with tempfile.TemporaryDirectory() as d:
        yield d


# ---- detect_format --------------------------------------------------------


class TestDetectFormat:
    def test_csv_extension(self):
        assert detect_format("data.csv") == "csv"

    def test_json_extension(self):
        assert detect_format("data.json") == "json"

    def test_case_insensitive(self):
        assert detect_format("DATA.CSV") == "csv"
        assert detect_format("DATA.JSON") == "json"

    def test_unsupported_extension(self):
        with pytest.raises(ValueError, match="Unsupported file extension"):
            detect_format("data.xml")

    def test_no_extension(self):
        with pytest.raises(ValueError, match="Unsupported file extension"):
            detect_format("data")


# ---- load_csv --------------------------------------------------------------


class TestLoadCSV:
    def test_basic_csv(self, tmp_dir):
        path = os.path.join(tmp_dir, "data.csv")
        with open(path, "w") as f:
            f.write("name,age\nAlice,30\nBob,25\n")
        rows = load_csv(path)
        assert len(rows) == 2
        assert rows[0] == {"name": "Alice", "age": "30"}
        assert rows[1] == {"name": "Bob", "age": "25"}

    def test_custom_delimiter(self, tmp_dir):
        path = os.path.join(tmp_dir, "data.csv")
        with open(path, "w") as f:
            f.write("name;age\nAlice;30\n")
        rows = load_csv(path, delimiter=";")
        assert rows == [{"name": "Alice", "age": "30"}]

    def test_file_not_found(self):
        with pytest.raises(FileNotFoundError):
            load_csv("/nonexistent/path.csv")

    def test_empty_file(self, tmp_dir):
        path = os.path.join(tmp_dir, "empty.csv")
        with open(path, "w") as f:
            f.write("")
        with pytest.raises(ValueError, match="empty"):
            load_csv(path)

    def test_whitespace_only_file(self, tmp_dir):
        path = os.path.join(tmp_dir, "ws.csv")
        with open(path, "w") as f:
            f.write("   \n  \n")
        with pytest.raises(ValueError, match="empty"):
            load_csv(path)

    def test_header_only_csv(self, tmp_dir):
        path = os.path.join(tmp_dir, "header_only.csv")
        with open(path, "w") as f:
            f.write("name,age\n")
        rows = load_csv(path)
        assert rows == []

    def test_unicode_csv(self, tmp_dir):
        path = os.path.join(tmp_dir, "uni.csv")
        with open(path, "w", encoding="utf-8") as f:
            f.write("name,city\nRene,Zurich\n")
        rows = load_csv(path, encoding="utf-8")
        assert rows[0]["city"] == "Zurich"


# ---- load_json --------------------------------------------------------------


class TestLoadJSON:
    def test_basic_json(self, tmp_dir):
        path = os.path.join(tmp_dir, "data.json")
        with open(path, "w") as f:
            json.dump([{"name": "Alice"}, {"name": "Bob"}], f)
        rows = load_json(path)
        assert len(rows) == 2
        assert rows[0]["name"] == "Alice"

    def test_empty_array(self, tmp_dir):
        path = os.path.join(tmp_dir, "empty.json")
        with open(path, "w") as f:
            json.dump([], f)
        assert load_json(path) == []

    def test_not_a_list(self, tmp_dir):
        path = os.path.join(tmp_dir, "obj.json")
        with open(path, "w") as f:
            json.dump({"key": "val"}, f)
        with pytest.raises(ValueError, match="Expected a JSON array"):
            load_json(path)

    def test_file_not_found(self):
        with pytest.raises(FileNotFoundError):
            load_json("/nonexistent/path.json")

    def test_invalid_json(self, tmp_dir):
        path = os.path.join(tmp_dir, "bad.json")
        with open(path, "w") as f:
            f.write("{broken")
        with pytest.raises(json.JSONDecodeError):
            load_json(path)


# ---- load_file ---------------------------------------------------------------


class TestLoadFile:
    def test_auto_csv(self, tmp_dir):
        path = os.path.join(tmp_dir, "data.csv")
        with open(path, "w") as f:
            f.write("a,b\n1,2\n")
        rows = load_file(path)
        assert rows == [{"a": "1", "b": "2"}]

    def test_auto_json(self, tmp_dir):
        path = os.path.join(tmp_dir, "data.json")
        with open(path, "w") as f:
            json.dump([{"x": 1}], f)
        rows = load_file(path)
        assert rows == [{"x": 1}]

    def test_unsupported_format(self):
        with pytest.raises(ValueError, match="Unsupported"):
            load_file("data.xml")
