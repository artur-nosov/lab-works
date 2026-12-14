"""Параметризовані декоратори @timed, @count_calls та @cached (Lab 6, Варіант 8)."""

from __future__ import annotations

import functools
import threading
import time
from collections.abc import Callable
from typing import Any, Literal, ParamSpec, Protocol, TypeAlias, TypeVar, cast

P = ParamSpec("P")
R = TypeVar("R")
R_co = TypeVar("R_co", covariant=True)
CacheKey: TypeAlias = tuple[tuple[Any, ...], tuple[tuple[str, Any], ...]]


class CountedFunction(Protocol[P, R_co]):
    """Callable, декорований @count_calls із методами статистики."""

    __name__: str
    __doc__: str | None
    __wrapped__: Callable[..., Any]

    def __call__(self, *args: P.args, **kwargs: P.kwargs) -> R_co: ...

    def call_count(self) -> int: ...

    def reset_count(self) -> None: ...


class CachedFunction(Protocol[P, R_co]):
    """Callable, декорований @cached із методами керування кешем."""

    __name__: str
    __doc__: str | None
    __wrapped__: Callable[..., Any]

    def __call__(self, *args: P.args, **kwargs: P.kwargs) -> R_co: ...

    def cache_clear(self) -> None: ...

    def cache_invalidate(
        self, predicate: Callable[[tuple[Any, ...], dict[str, Any]], bool]
    ) -> int: ...


def timed(
    label: str | None = None,
    *,
    unit: Literal["s", "ms", "us"] = "ms",
    logger: Callable[[str], None] = print,
    clock: Callable[[], float] = time.perf_counter,
) -> Callable[[Callable[P, R]], Callable[P, R]]:
    """Фабрика декоратора для вимірювання часу виконання функції."""
    if unit not in ("s", "ms", "us"):
        raise ValueError("unit має бути 's', 'ms' або 'us'.")
    factor = {"s": 1.0, "ms": 1e3, "us": 1e6}[unit]

    def decorator(func: Callable[P, R]) -> Callable[P, R]:
        name = label or func.__name__

        @functools.wraps(func)
        def wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
            started = clock()
            try:
                return func(*args, **kwargs)
            finally:
                elapsed = (clock() - started) * factor
                logger(f"[timed] {name} took {elapsed:.3f} {unit}")

        return wrapper

    return decorator


def count_calls(
    *,
    start: int = 0,
    logger: Callable[[str], None] | None = None,
) -> Callable[[Callable[P, R]], CountedFunction[P, R]]:
    """Параметризований декоратор, що рахує виклики функції у замиканні."""
    if start < 0:
        raise ValueError("start має бути >= 0.")

    def decorator(func: Callable[P, R]) -> CountedFunction[P, R]:
        count = start
        lock = threading.RLock()

        @functools.wraps(func)
        def wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
            nonlocal count
            with lock:
                count += 1
                current = count
            if logger is not None:
                logger(f"[count] {func.__name__} call #{current}")
            return func(*args, **kwargs)

        def call_count() -> int:
            with lock:
                return count

        def reset_count() -> None:
            nonlocal count
            with lock:
                count = start

        wrapper.call_count = call_count  # type: ignore[attr-defined]
        wrapper.reset_count = reset_count  # type: ignore[attr-defined]
        return cast(CountedFunction[P, R], wrapper)

    return decorator


def make_key(args: tuple[Any, ...], kwargs: dict[str, Any]) -> CacheKey:
    """Формує ключ кешу для хешованих аргументів."""
    try:
        key: CacheKey = (args, tuple(sorted(kwargs.items())))
        hash(key)
        return key
    except TypeError as error:
        raise TypeError("Аргументи функції мають бути хешованими.") from error


def cached(
    *,
    ttl: float | None = None,
    time_fn: Callable[[], float] = time.time,
) -> Callable[[Callable[P, R]], CachedFunction[P, R]]:
    """Кешує результати викликів із TTL і методами інвалідації."""
    if ttl is not None and ttl < 0:
        raise ValueError("ttl не може бути від'ємним.")

    def decorator(func: Callable[P, R]) -> CachedFunction[P, R]:
        cache: dict[CacheKey, tuple[float | None, R]] = {}
        lock = threading.RLock()

        @functools.wraps(func)
        def wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
            key = make_key(args, kwargs)
            with lock:
                now = time_fn()
                entry = cache.get(key)
                if entry is not None:
                    expires_at, value = entry
                    if expires_at is None or now < expires_at:
                        return value
                    del cache[key]
                value = func(*args, **kwargs)
                expires_at = None if ttl is None else time_fn() + ttl
                cache[key] = (expires_at, value)
                return value

        def cache_clear() -> None:
            with lock:
                cache.clear()

        def cache_invalidate(
            predicate: Callable[[tuple[Any, ...], dict[str, Any]], bool],
        ) -> int:
            removed = 0
            with lock:
                for key in list(cache):
                    args_key, kwargs_key = key
                    if predicate(args_key, dict(kwargs_key)):
                        del cache[key]
                        removed += 1
            return removed

        wrapper.cache_clear = cache_clear  # type: ignore[attr-defined]
        wrapper.cache_invalidate = cache_invalidate  # type: ignore[attr-defined]
        return cast(CachedFunction[P, R], wrapper)

    return decorator
