"""Тести для лінивого аналізу логів (Lab 5, Варіант 8)."""

from __future__ import annotations

from collections.abc import Iterator

import pytest

from streams import (
    drop,
    filter_log_levels,
    first_alert_windows,
    logs_after_boot,
    logs_before_fatal,
    numbered_alerts,
    prefix_error_counts,
    sliding_window,
    take,
)


def test_filter_log_levels_and_take() -> None:
    lines = [
        "INFO start",
        "WARNING low disk",
        "DEBUG details",
        "ERROR failed socket",
        "WARNING retry",
        "ERROR crash",
    ]
    alerts = take(2, filter_log_levels(lines))
    assert alerts == ["WARNING low disk", "ERROR failed socket"]


def test_lazy_evaluation_reads_only_needed_lines() -> None:
    reads = 0

    def tracked_source() -> Iterator[str]:
        nonlocal reads
        entries = [
            "INFO ok",
            "ERROR first",
            "INFO ok 2",
            "WARNING second",
            "ERROR third (should not be read)",
            "ERROR fourth (should not be read)",
        ]
        for entry in entries:
            reads += 1
            yield entry

    first_two = take(2, filter_log_levels(tracked_source()))
    assert first_two == ["ERROR first", "WARNING second"]
    assert reads == 4


def test_first_alert_windows_groups_adjacent_alerts() -> None:
    lines = [
        "INFO a",
        "ERROR e1",
        "INFO b",
        "WARNING w1",
        "ERROR e2",
        "WARNING w2",
    ]
    windows = list(first_alert_windows(lines, limit=3, window_size=2))
    assert windows == [
        ("ERROR e1", "WARNING w1"),
        ("WARNING w1", "ERROR e2"),
    ]


def test_take_drop_and_numbered_alerts() -> None:
    lines = ["ERROR a", "WARNING b", "ERROR c", "WARNING d"]
    assert take(0, filter_log_levels(lines)) == []
    assert list(drop(2, numbered_alerts(lines))) == [
        (3, "ERROR c"),
        (4, "WARNING d"),
    ]


def test_sliding_window_edge_cases() -> None:
    assert list(sliding_window(["a", "b"], 3)) == []
    assert list(sliding_window([], 2)) == []
    with pytest.raises(ValueError):
        list(sliding_window(["a"], 0))
    with pytest.raises(ValueError):
        take(-1, [])
    with pytest.raises(ValueError):
        drop(-1, [])


def test_prefix_error_counts_and_conditional_iterators() -> None:
    lines = [
        "DEBUG boot",
        "INFO ready",
        "ERROR db",
        "WARNING cache",
        "ERROR api",
        "FATAL shutdown",
        "ERROR after fatal",
    ]
    assert list(prefix_error_counts(lines)) == [0, 0, 1, 1, 2, 2, 3]
    assert list(logs_before_fatal(lines)) == [
        "DEBUG boot",
        "INFO ready",
        "ERROR db",
        "WARNING cache",
        "ERROR api",
    ]
    assert take(2, logs_after_boot(lines)) == ["INFO ready", "ERROR db"]


def test_empty_source_and_invalid_levels() -> None:
    assert list(filter_log_levels([])) == []
    assert list(first_alert_windows([], limit=5, window_size=2)) == []
    with pytest.raises(ValueError):
        list(filter_log_levels(["ERROR x"], levels=()))
