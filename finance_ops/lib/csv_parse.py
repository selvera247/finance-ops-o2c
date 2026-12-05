"""Shared CSV alias mapping for free-wedge uploads (visibility + leakage).

Column names from ERP/CRM exports vary; normalize headers and map aliases
into a stable destination schema without changing parser behavior.
"""

from __future__ import annotations

import csv
import io
from pathlib import Path
from typing import Any, BinaryIO, TextIO

CsvSource = str | Path | TextIO | BinaryIO | bytes | bytearray


def norm_header(name: str) -> str:
    return "".join(
        ch for ch in name.strip().lower().replace(" ", "_") if ch.isalnum() or ch == "_"
    )


def map_row(
    raw: dict[str, str],
    aliases: dict[str, tuple[str, ...]],
) -> dict[str, Any]:
    norm = {norm_header(k): (v or "").strip() for k, v in raw.items() if k is not None}
    # also allow keys without underscores
    flat = {k.replace("_", ""): v for k, v in norm.items()}
    out: dict[str, Any] = {}
    for dest, names in aliases.items():
        val = ""
        for n in names:
            key = norm_header(n)
            if key in norm and norm[key] != "":
                val = norm[key]
                break
            compact = key.replace("_", "")
            if compact in flat and flat[compact] != "":
                val = flat[compact]
                break
        out[dest] = val
    return out


def read_csv_rows(source: CsvSource) -> list[dict[str, str]]:
    if isinstance(source, (str, Path)):
        with Path(source).open(newline="", encoding="utf-8-sig") as fh:
            return list(csv.DictReader(fh))
    if isinstance(source, (bytes, bytearray)):
        return list(csv.DictReader(io.StringIO(source.decode("utf-8-sig"))))
    raw = source.read()
    if isinstance(raw, bytes):
        return list(csv.DictReader(io.StringIO(raw.decode("utf-8-sig"))))
    return list(csv.DictReader(io.StringIO(raw)))
