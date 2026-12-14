"""Лінивий аналіз потоку логів з генераторами та itertools (Lab 5, Варіант 8)."""

from __future__ import annotations

from collections import deque
from collections.abc import Iterable, Iterator
from itertools import accumulate, count, dropwhile, islice, takewhile
from typing import TypeVar

T = TypeVar("T")

DEFAULT_ALERT_LEVELS: tuple[str, ...] = ("ERROR", "WARNING")


def log_stream(lines: Iterable[str]) -> Iterator[str]:
    """Ліниво нормалізує рядки журналу, пропускаючи порожні рядки."""
    for raw in lines:
        cleaned = raw.strip()
        if cleaned:
            yield cleaned


def filter_log_levels(
    lines: Iterable[str],
    levels: tuple[str, ...] = DEFAULT_ALERT_LEVELS,
) -> Iterator[str]:
    """Ліниво відбирає рядки логів, що містять заданий рівень (ERROR/WARNING)."""
    normalized_levels = tuple(level.strip().upper() for level in levels)
    if not normalized_levels:
        raise ValueError("Список рівнів фільтрації не може бути порожнім.")
    for line in log_stream(lines):
        upper_line = line.upper()
        if any(level in upper_line for level in normalized_levels):
            yield line


def take(n: int, source: Iterable[T]) -> list[T]:
    """Повертає перші n елементів потоку без матеріалізації решти."""
    if n < 0:
        raise ValueError("n не може бути від'ємним.")
    return list(islice(source, n))


def drop(n: int, source: Iterable[T]) -> Iterator[T]:
    """Ліниво пропускає перші n елементів потоку."""
    if n < 0:
        raise ValueError("n не може бути від'ємним.")
    iterator = iter(source)
    next(islice(iterator, n, n), None)
    return iterator


def sliding_window(source: Iterable[T], k: int) -> Iterator[tuple[T, ...]]:
    """Групує сусідні елементи потоку у ковзні вікна розміру k."""
    if k <= 0:
        raise ValueError("Розмір вікна k має бути додатним.")
    iterator = iter(source)
    window: deque[T] = deque(maxlen=k)
    for _ in range(k):
        try:
            window.append(next(iterator))
        except StopIteration:
            return
    yield tuple(window)
    for item in iterator:
        window.append(item)
        yield tuple(window)


def first_alert_windows(
    lines: Iterable[str],
    limit: int,
    window_size: int,
    levels: tuple[str, ...] = DEFAULT_ALERT_LEVELS,
) -> Iterator[tuple[str, ...]]:
    """Відфільтровує ERROR/WARNING, бере перші limit збігів і групує їх у вікна."""
    if limit < 0:
        raise ValueError("limit не може бути від'ємним.")
    alerts = islice(filter_log_levels(lines, levels), limit)
    yield from sliding_window(alerts, window_size)


def numbered_alerts(
    lines: Iterable[str],
    levels: tuple[str, ...] = DEFAULT_ALERT_LEVELS,
) -> Iterator[tuple[int, str]]:
    """Нумерує відфільтровані тривожні записи, починаючи з 1 (itertools.count)."""
    yield from zip(count(1), filter_log_levels(lines, levels))


def prefix_error_counts(lines: Iterable[str]) -> Iterator[int]:
    """Накопичує префіксну кількість ERROR-рядків через itertools.accumulate."""
    flags = (1 if "ERROR" in line.upper() else 0 for line in log_stream(lines))
    yield from accumulate(flags)


def logs_before_fatal(lines: Iterable[str]) -> Iterator[str]:
    """Читає журнал до першого критичного повідомлення FATAL (takewhile)."""
    yield from takewhile(lambda line: "FATAL" not in line.upper(), log_stream(lines))


def logs_after_boot(lines: Iterable[str]) -> Iterator[str]:
    """Пропускає початкові DEBUG-рядки старту сервісу (dropwhile)."""
    yield from dropwhile(lambda line: "DEBUG" in line.upper(), log_stream(lines))
