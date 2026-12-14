"""Функціональний конвеєр обробки музичного каталогу (Lab 7, Варіант 8)."""

from __future__ import annotations

from functools import partial, reduce
from operator import itemgetter, methodcaller
from typing import Any, Callable, Iterable, TypeVar

from loaders import load_tracks

T = TypeVar("T")


def pipeline(value: T, *funcs: Callable[[Any], Any]) -> Any:
    """Послідовно передає результат кожної функції наступній (functools.reduce)."""
    return reduce(lambda current, func: func(current), funcs, value)


get_title = itemgetter("title")
get_artist = itemgetter("artist")
get_genre = itemgetter("genre")
get_duration = itemgetter("duration")
get_plays = itemgetter("plays")
strip_text = methodcaller("strip")
title_text = methodcaller("title")
lower_text = methodcaller("lower")


def normalize_track(row: dict[str, Any]) -> dict[str, Any]:
    """Очищує рядкові поля й приводить числові поля треку до коректних типів."""
    required = {"title", "artist", "genre", "duration", "plays"}
    missing = required.difference(row)
    if missing:
        raise ValueError(f"У записі відсутні поля: {', '.join(sorted(missing))}")

    title = title_text(strip_text(str(get_title(row))))
    artist = title_text(strip_text(str(get_artist(row))))
    genre = lower_text(strip_text(str(get_genre(row))))
    if not title or not artist or not genre:
        raise ValueError("Поля title, artist і genre не можуть бути порожніми")

    duration = float(get_duration(row))
    plays = int(get_plays(row))
    if duration <= 0 or plays < 0:
        raise ValueError("duration має бути > 0, а plays >= 0")

    return {
        "title": title,
        "artist": artist,
        "genre": genre,
        "duration": duration,
        "plays": plays,
    }


def matches_genre(row: dict[str, Any], genre: str | None) -> bool:
    """Перевіряє відповідність жанру треку (якщо genre не None)."""
    if genre is None:
        return True
    return str(get_genre(row)) == str(lower_text(strip_text(genre)))


def map_with(function: Callable[[Any], Any]) -> Callable[[Iterable[Any]], map[Any]]:
    return partial(map, function)


def filter_with(
    predicate: Callable[[Any], bool],
) -> Callable[[Iterable[Any]], filter[Any]]:
    return partial(filter, predicate)


def take_top(count: int, rows: Iterable[dict[str, Any]]) -> list[dict[str, Any]]:
    if count < 0:
        raise ValueError("top не може бути від'ємним")
    return list(rows)[:count]


def total_plays(rows: Iterable[dict[str, Any]]) -> int:
    """Агрегує сумарну кількість прослуховувань через functools.reduce."""
    return reduce(lambda acc, row: acc + int(get_plays(row)), rows, 0)


def clean_and_rank(
    source: object,
    *,
    genre: str | None = None,
    top: int = 3,
) -> list[dict[str, Any]]:
    """Завантажує треки, очищує, фільтрує за жанром, сортує та бере Top-N."""
    if top < 0:
        raise ValueError("top не може бути від'ємним")

    normalize_stage = map_with(normalize_track)
    genre_stage = filter_with(partial(matches_genre, genre=genre))
    sort_stage = partial(
        sorted,
        key=lambda row: (-int(get_plays(row)), str(get_title(row)).casefold()),
    )
    top_stage = partial(take_top, top)

    return list(
        pipeline(
            load_tracks(source),
            normalize_stage,
            genre_stage,
            list,
            sort_stage,
            top_stage,
        )
    )
