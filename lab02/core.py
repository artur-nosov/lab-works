"""Pure functional core for bank account turnover pipeline (Variant 8)."""

from __future__ import annotations

from functools import reduce
from itertools import islice
from typing import Callable, Iterable, List, Optional, TypedDict, TypeVar

T = TypeVar("T")


class Record(TypedDict, total=False):
    """Bank client account record."""

    id: int
    name: str
    city: str
    transactions: List[float]
    turnover: float


AccountRecord = Record


class _Accumulator(TypedDict):
    count: int
    turnover: float


class TurnoverStats(TypedDict):
    """Aggregated turnover statistics produced by reduce_stats."""

    count: int
    turnover: float
    avg_turnover: float


StageFn = Callable[[Iterable[Record]], Iterable[Record]]


def compose(*funcs: Callable[[T], T]) -> Callable[[T], T]:
    """Compose functions right-to-left: compose(f, g)(x) == f(g(x))."""

    def _composed(value: T) -> T:
        result = value
        for fn in reversed(funcs):
            result = fn(result)
        return result

    return _composed


def pipe(*funcs: Callable[[T], T]) -> Callable[[T], T]:
    """Compose functions left-to-right: pipe(f, g)(x) == g(f(x))."""

    def _piped(value: T) -> T:
        result = value
        for fn in funcs:
            result = fn(result)
        return result

    return _piped


def juxt(*funcs: Callable[[T], object]) -> Callable[[T], tuple[object, ...]]:
    """Apply several functions to one argument and return a tuple of results."""
    return lambda x: tuple(fn(x) for fn in funcs)


def _copy_record(
    rec: Record,
    *,
    name: Optional[str] = None,
    turnover: Optional[float] = None,
) -> Record:
    """Return a shallowly isolated new Record without mutating input structures."""
    copied = Record(
        id=rec.get("id", 0),
        name=name if name is not None else rec.get("name", ""),
        city=rec.get("city", ""),
        transactions=list(rec.get("transactions", [])),
    )
    if turnover is not None:
        copied["turnover"] = turnover
    elif "turnover" in rec:
        copied["turnover"] = rec["turnover"]
    return copied


def normalize_names() -> StageFn:
    """Normalize client names into Title Case without mutating input records."""
    return lambda recs: map(
        lambda r: _copy_record(r, name=str(r.get("name", "")).strip().title()),
        recs,
    )


def with_turnover() -> StageFn:
    """Compute account turnover as the sum of transaction amounts."""
    return lambda recs: map(
        lambda r: _copy_record(r, turnover=float(sum(r.get("transactions", [])))),
        recs,
    )


def boost_city(city: str, factor: float) -> StageFn:
    """Multiply turnover by factor for accounts belonging to the target city."""
    if factor <= 0:
        raise ValueError(f"Boost factor must be positive: {factor}")
    target = city.strip().lower()
    return lambda recs: map(
        lambda r: _copy_record(
            r,
            turnover=float(r.get("turnover", 0.0))
            * (factor if str(r.get("city", "")).strip().lower() == target else 1.0),
        ),
        recs,
    )


def filter_min_turnover(min_turnover: float) -> StageFn:
    """Keep only accounts whose turnover meets or exceeds min_turnover."""
    return lambda recs: filter(
        lambda r: float(r.get("turnover", 0.0)) >= min_turnover,
        recs,
    )


def sort_by_turnover_desc() -> StageFn:
    """Sort accounts by descending turnover and ascending id as tie-breaker."""
    return lambda recs: sorted(
        recs,
        key=lambda r: (-float(r.get("turnover", 0.0)), int(r.get("id", 0))),
    )


def take(n: int) -> StageFn:
    """Take at most the first n records from the stream."""
    if n < 0:
        raise ValueError(f"Top-N limit must be non-negative: {n}")
    return lambda recs: list(islice(recs, n))


def reduce_stats(recs: Iterable[Record]) -> TurnoverStats:
    """Aggregate count, total turnover, and average turnover using reduce."""
    init = _Accumulator(count=0, turnover=0.0)
    acc = reduce(
        lambda a, r: _Accumulator(
            count=a["count"] + 1,
            turnover=a["turnover"] + float(r.get("turnover", 0.0)),
        ),
        recs,
        init,
    )
    avg = acc["turnover"] / acc["count"] if acc["count"] > 0 else 0.0
    return TurnoverStats(
        count=acc["count"],
        turnover=acc["turnover"],
        avg_turnover=avg,
    )


def build_pipeline(
    top_n: int = 3,
    city: str = "Lviv",
    factor: float = 1.1,
    min_turnover: float = 0.0,
) -> Callable[[Iterable[Record]], List[Record]]:
    """Build the full account-processing pipeline using functional composition."""
    pipeline = compose(
        take(top_n),
        sort_by_turnover_desc(),
        filter_min_turnover(min_turnover),
        boost_city(city, factor),
        with_turnover(),
        normalize_names(),
    )
    return lambda recs: list(pipeline(recs))
