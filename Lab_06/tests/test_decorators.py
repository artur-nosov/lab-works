"""Тести декораторів @timed, @count_calls та @cached (Lab 6, Варіант 8)."""

import pytest

from decorators import cached, count_calls, timed


def test_timed_uses_injected_clock_and_logger_and_preserves_metadata() -> None:
    ticks = iter([1.0, 1.012345])
    messages: list[str] = []

    @timed("work", unit="ms", logger=messages.append, clock=lambda: next(ticks))
    def work(value: int) -> int:
        """Multiply a value."""
        return value * value

    assert work(5) == 25
    assert work.__name__ == "work"
    assert work.__doc__ == "Multiply a value."
    assert hasattr(work, "__wrapped__")
    assert any("12.345 ms" in message for message in messages)


def test_timed_logs_even_when_function_raises() -> None:
    ticks = iter([0.0, 0.01])
    messages: list[str] = []

    @timed(logger=messages.append, clock=lambda: next(ticks))
    def fail() -> None:
        raise RuntimeError("broken")

    with pytest.raises(RuntimeError):
        fail()
    assert len(messages) == 1


def test_count_calls_tracks_and_resets_and_preserves_metadata() -> None:
    logs: list[str] = []

    @count_calls(logger=logs.append)
    def square(x: int) -> int:
        """Return square."""
        return x * x

    assert square(3) == 9
    assert square(4) == 16
    assert square.call_count() == 2
    assert len(logs) == 2
    assert square.__name__ == "square"
    assert square.__doc__ == "Return square."
    assert hasattr(square, "__wrapped__")

    square.reset_count()
    assert square.call_count() == 0


def test_count_calls_validates_start() -> None:
    with pytest.raises(ValueError):
        count_calls(start=-1)


def test_cached_ttl_and_invalidation() -> None:
    now = {"value": 100.0}
    hits = {"count": 0}

    @cached(ttl=5.0, time_fn=lambda: now["value"])
    def price(product_id: int) -> int:
        hits["count"] += 1
        return product_id * 10

    assert price(4) == 40
    assert price(4) == 40
    assert hits["count"] == 1
    now["value"] += 6.0
    assert price(4) == 40
    assert hits["count"] == 2
    assert price(5) == 50
    removed = price.cache_invalidate(lambda args, _kwargs: args == (5,))
    assert removed == 1
    price.cache_clear()
    assert price(4) == 40
    assert hits["count"] == 4


def test_cached_rejects_unhashable_arguments_and_negative_ttl() -> None:
    @cached()
    def count_items(items: list[int]) -> int:
        return len(items)

    with pytest.raises(TypeError):
        count_items([1, 2])
    with pytest.raises(ValueError):
        cached(ttl=-1.0)
