"""Профілювання навчальних алгоритмів (Lab 6, Варіант 8)."""

from __future__ import annotations

from collections.abc import Callable
from typing import Any

from closures import make_counter, make_logger
from decorators import cached, count_calls, timed


def build_fib_profiles(
    *,
    clock: Callable[[], float] | None = None,
) -> dict[str, Any]:
    """Будує три алгоритми Фібоначчі, обгорнуті декораторами профілювання."""
    logs: list[str] = []
    logger = make_logger("PROFILE", logs.append)
    manual_counter = make_counter()

    def _clock() -> float:
        if clock is not None:
            return clock()
        return 0.0

    # 1. Наївна рекурсія
    @count_calls()
    def fib_naive(n: int) -> int:
        """Наївний рекурсивний Фібоначчі."""
        manual_counter()
        if n < 2:
            return n
        return fib_naive(n - 1) + fib_naive(n - 2)

    timed_naive = timed("fib_naive", unit="ms", logger=logger, clock=_clock)(fib_naive)

    # 2. Мемоізована рекурсія (@cached ззовні @count_calls)
    @count_calls()
    def _fib_inner(n: int) -> int:
        if n < 2:
            return n
        return fib_memo(n - 1) + fib_memo(n - 2)

    fib_memo = cached(ttl=60.0)(_fib_inner)
    timed_memo = timed("fib_memo", unit="ms", logger=logger, clock=_clock)(fib_memo)

    # 3. Ітеративний алгоритм
    @count_calls()
    def fib_iter(n: int) -> int:
        """Ітеративний Фібоначчі за лінійний час."""
        a, b = 0, 1
        for _ in range(n):
            a, b = b, a + b
        return a

    timed_iter = timed("fib_iter", unit="ms", logger=logger, clock=_clock)(fib_iter)

    return {
        "fib_naive": fib_naive,
        "timed_naive": timed_naive,
        "fib_memo_inner": _fib_inner,
        "fib_memo": fib_memo,
        "timed_memo": timed_memo,
        "fib_iter": fib_iter,
        "timed_iter": timed_iter,
        "manual_counter": manual_counter,
        "logs": logs,
    }


def main() -> None:
    """Порівнює кількість викликів і час виконання трьох алгоритмів."""
    import time

    n = 15
    profiles = build_fib_profiles(clock=time.perf_counter)

    print("=== Лабораторна робота 6 — варіант 8 (Профілювання алгоритмів) ===")
    res_naive = profiles["timed_naive"](n)
    res_memo = profiles["timed_memo"](n)
    res_iter = profiles["timed_iter"](n)

    print(f"fib({n}) результати: naive={res_naive}, memo={res_memo}, iter={res_iter}")
    print(f"Виклики fib_naive:      {profiles['fib_naive'].call_count()}")
    print(f"Виклики fib_memo inner: {profiles['fib_memo_inner'].call_count()}")
    print(f"Виклики fib_iter:       {profiles['fib_iter'].call_count()}")
    print(f"Лічильник make_counter: {profiles['manual_counter']() - 1}")
    print("Лог профілювання:")
    for line in profiles["logs"]:
        print(" ", line)


if __name__ == "__main__":
    main()
