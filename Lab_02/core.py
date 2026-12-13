"""Pure functional core for bank account turnover pipeline (Lab 2, Variant 8)."""

from __future__ import annotations

from functools import reduce
from itertools import islice
from typing import Any, Callable, Iterable, Iterator, TypedDict, cast

from typing_extensions import NotRequired


class Account(TypedDict):
    """Typed bank client account record."""

    id: int
    name: str
    city: str
    transactions: list[float]
    turnover: NotRequired[float]


Stats = dict[str, float]
Transform = Callable[[Iterable[Account]], Iterable[Account]]


def compose(*functions: Callable[[Any], Any]) -> Callable[[Any], Any]:
    """Compose functions right-to-left: compose(f, g)(x) == f(g(x))."""

    def composed(value: Any) -> Any:
        result = value
        for function in reversed(functions):
            result = function(result)
        return result

    return composed


def pipe(*functions: Callable[[Any], Any]) -> Callable[[Any], Any]:
    """Compose functions left-to-right: pipe(f, g)(x) == g(f(x))."""

    def piped(value: Any) -> Any:
        result = value
        for function in functions:
            result = function(result)
        return result

    return piped


def normalize_names() -> Transform:
    """Return a pure transform that formats client names in Title Case."""
    return lambda accounts: (
        {
            **account,
            "name": account["name"].strip().title(),
            "transactions": list(account["transactions"]),
        }
        for account in accounts
    )


def with_turnover() -> Transform:
    """Compute account turnover as the sum of transaction amounts."""

    def transform(accounts: Iterable[Account]) -> Iterator[Account]:
        for account in accounts:
            tx_copy = list(account["transactions"])
            turnover = float(sum(tx_copy))
            yield {
                **account,
                "transactions": tx_copy,
                "turnover": turnover,
            }

    return transform


def apply_city_factor(city: str, factor: float) -> Transform:
    """Multiply turnover by factor for accounts in the specified city."""
    if factor <= 0:
        raise ValueError(f"City factor must be positive: {factor}")
    target = city.strip().lower()

    def transform(accounts: Iterable[Account]) -> Iterator[Account]:
        for account in accounts:
            current = float(account.get("turnover", 0.0))
            updated = (
                current * factor
                if account["city"].strip().lower() == target
                else current
            )
            yield {
                **account,
                "transactions": list(account["transactions"]),
                "turnover": updated,
            }

    return transform


def only_above_min_turnover(min_turnover: float) -> Transform:
    """Keep only accounts whose turnover meets the minimum threshold."""
    return lambda accounts: (
        account
        for account in accounts
        if float(account.get("turnover", 0.0)) >= min_turnover
    )


def sort_and_take(top_n: int) -> Transform:
    """Sort by descending turnover (tie-breaker ascending id) and take Top-N."""

    def transform(accounts: Iterable[Account]) -> list[Account]:
        ordered = sorted(
            accounts,
            key=lambda account: (
                -float(account.get("turnover", 0.0)),
                account["id"],
            ),
        )
        return list(islice(ordered, max(0, top_n)))

    return transform


def build_pipeline(
    top_n: int = 5,
    boost_city: str = "Львів",
    factor: float = 1.1,
    min_turnover: float = 1000.0,
) -> Callable[[Iterable[Account]], list[Account]]:
    """Build the full functional bank account pipeline via compose."""
    pipeline = compose(
        sort_and_take(top_n),
        only_above_min_turnover(min_turnover),
        apply_city_factor(boost_city, factor),
        with_turnover(),
        normalize_names(),
    )
    return cast(Callable[[Iterable[Account]], list[Account]], pipeline)


def reduce_stats(accounts: Iterable[Account]) -> Stats:
    """Aggregate count, total turnover, and average turnover using reduce."""
    initial: Stats = {"count": 0.0, "turnover": 0.0}
    accumulated = reduce(
        lambda acc, account: {
            "count": acc["count"] + 1.0,
            "turnover": acc["turnover"] + float(account.get("turnover", 0.0)),
        },
        accounts,
        initial,
    )
    count = accumulated["count"]
    return {
        "count": count,
        "turnover": accumulated["turnover"],
        "avg_turnover": accumulated["turnover"] / count if count else 0.0,
    }
