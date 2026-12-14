"""Поліморфне завантаження музичного каталогу (Lab 7, Варіант 8)."""

from __future__ import annotations

import csv
import io
import json
from functools import singledispatch
from pathlib import Path
from typing import Any

Record = dict[str, Any]


def _load_text(text: str, suffix: str = "") -> list[Record]:
    """Розбирає JSON або CSV-текст залежно від суфікса джерела."""
    if suffix.lower() == ".csv":
        return [dict(row) for row in csv.DictReader(io.StringIO(text))]
    parsed = json.loads(text)
    if not isinstance(parsed, list) or any(not isinstance(row, dict) for row in parsed):
        raise ValueError("Очікується JSON-масив об'єктів")
    return parsed


@singledispatch
def load_tracks(source: object) -> list[Record]:
    """Завантажує треки з підтримуваного джерела (JSON/CSV/Path/файл/list)."""
    raise TypeError(f"Непідтримуваний тип джерела: {type(source)!r}")


@load_tracks.register(str)
def _(source: str) -> list[Record]:
    stripped = source.strip()
    if stripped.startswith("["):
        return _load_text(stripped)
    path = Path(source)
    return _load_text(path.read_text(encoding="utf-8"), path.suffix)


@load_tracks.register(Path)
def _(source: Path) -> list[Record]:
    return _load_text(source.read_text(encoding="utf-8"), source.suffix)


@load_tracks.register(io.TextIOBase)
def _(source: io.TextIOBase) -> list[Record]:
    name = getattr(source, "name", "")
    return _load_text(source.read(), Path(str(name)).suffix)


@load_tracks.register(list)
def _(source: list[Any]) -> list[Record]:
    if any(not isinstance(row, dict) for row in source):
        raise ValueError("Очікується список словників")
    return [dict(row) for row in source]
