"""Load and parse data from CSV and JSON files."""

from __future__ import annotations

import csv
import json
import os
from typing import Any


def load_csv(path: str, *, delimiter: str = ",", encoding: str = "utf-8") -> list[dict[str, str]]:
    """Read a CSV file and return a list of row dicts.

    Parameters
    ----------
    path : str
        Filesystem path to the CSV file.
    delimiter : str
        Column delimiter (default ``","``).
    encoding : str
        File encoding (default ``"utf-8"``).

    Returns
    -------
    list[dict[str, str]]
        Each dict maps column header to cell value.

    Raises
    ------
    FileNotFoundError
        If *path* does not exist.
    ValueError
        If the file is empty or has no header row.
    """
    if not os.path.isfile(path):
        raise FileNotFoundError(f"CSV file not found: {path}")

    with open(path, encoding=encoding, newline="") as fh:
        content = fh.read()

    if not content.strip():
        raise ValueError(f"CSV file is empty: {path}")

    reader = csv.DictReader(content.splitlines(), delimiter=delimiter)
    if reader.fieldnames is None:
        raise ValueError(f"CSV file has no header row: {path}")

    return list(reader)


def load_json(path: str, *, encoding: str = "utf-8") -> list[dict[str, Any]]:
    """Read a JSON file containing an array of objects.

    Parameters
    ----------
    path : str
        Filesystem path to the JSON file.
    encoding : str
        File encoding (default ``"utf-8"``).

    Returns
    -------
    list[dict[str, Any]]

    Raises
    ------
    FileNotFoundError
        If *path* does not exist.
    ValueError
        If the top-level JSON value is not a list.
    json.JSONDecodeError
        If the file is not valid JSON.
    """
    if not os.path.isfile(path):
        raise FileNotFoundError(f"JSON file not found: {path}")

    with open(path, encoding=encoding) as fh:
        data = json.load(fh)

    if not isinstance(data, list):
        raise ValueError(f"Expected a JSON array, got {type(data).__name__}")

    return data


def detect_format(path: str) -> str:
    """Return ``"csv"`` or ``"json"`` based on file extension.

    Raises
    ------
    ValueError
        If the extension is not recognised.
    """
    ext = os.path.splitext(path)[1].lower()
    if ext == ".csv":
        return "csv"
    if ext == ".json":
        return "json"
    raise ValueError(f"Unsupported file extension: {ext!r}")


def load_file(path: str, **kwargs: Any) -> list[dict[str, Any]]:
    """Auto-detect format and load *path*."""
    fmt = detect_format(path)
    if fmt == "csv":
        return load_csv(path, **kwargs)
    return load_json(path, **kwargs)
