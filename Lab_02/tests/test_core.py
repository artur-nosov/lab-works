"""Unit tests for Lab 2 bank account turnover pipeline (Variant 8)."""

from copy import deepcopy
from typing import Any, cast

import pytest

from core import (
    Account,
    apply_city_factor,
    build_pipeline,
    compose,
    pipe,
    reduce_stats,
    sort_and_take,
    with_turnover,
)


def sample_accounts() -> list[Account]:
    """Return sample bank account records for tests."""
    return [
        {
            "id": 3,
            "name": "анна мельник",
            "city": "Львів",
            "transactions": [1000.0, 1000.0],
        },
        {
            "id": 1,
            "name": "іван бондар",
            "city": "Київ",
            "transactions": [1500.0, 1000.0],
        },
        {
            "id": 2,
            "name": "олена коваль",
            "city": "Львів",
            "transactions": [1200.0, 800.0],
        },
        {
            "id": 4,
            "name": "петро савчук",
            "city": "Одеса",
            "transactions": [400.0, 300.0],
        },
    ]


def test_top_n_and_two_sort_keys() -> None:
    """Sort descending by turnover and break ties by ascending id."""
    accounts = list(with_turnover()(sample_accounts()))
    result = sort_and_take(3)(accounts)
    # id=1: 2500.0, id=2: 2000.0, id=3: 2000.0 (tie -> 2 before 3)
    assert [account["id"] for account in result] == [1, 2, 3]


def test_input_records_are_not_mutated() -> None:
    """Transformations never mutate input records or inner transaction lists."""
    accounts = sample_accounts()
    original = deepcopy(accounts)
    result = build_pipeline(top_n=3)(accounts)
    assert accounts == original
    result[0]["transactions"].append(99999.0)
    assert accounts == original


def test_city_factor_applied_only_to_selected_city() -> None:
    """City factor multiplies turnover only for matching city accounts."""
    prepared = list(with_turnover()(sample_accounts()))
    result = list(apply_city_factor("Львів", 1.1)(prepared))
    by_id = {account["id"]: account for account in result}
    assert by_id[2]["turnover"] == pytest.approx(2200.0)
    assert by_id[1]["turnover"] == pytest.approx(2500.0)


def test_reduce_stats() -> None:
    """reduce_stats computes count, turnover sum, and average turnover."""
    prepared = list(with_turnover()(sample_accounts()[:2]))
    stats = reduce_stats(prepared)
    assert stats["count"] == 2.0
    assert stats["turnover"] == pytest.approx(4500.0)
    assert stats["avg_turnover"] == pytest.approx(2250.0)

    empty_stats = reduce_stats([])
    assert empty_stats == {"count": 0.0, "turnover": 0.0, "avg_turnover": 0.0}


def test_compose_applies_functions_right_to_left() -> None:
    """compose applies functions right-to-left; pipe applies left-to-right."""
    pipeline = compose(
        cast(Any, lambda value: value + 3),
        cast(Any, lambda value: value * 2),
    )
    assert pipeline(4) == 11

    piped = pipe(
        cast(Any, lambda value: value * 2),
        cast(Any, lambda value: value + 3),
    )
    assert piped(4) == 11


def test_full_pipeline_filters_and_limits_results() -> None:
    """Full pipeline filters below min_turnover, boosts city, and limits Top-N."""
    result = build_pipeline(
        top_n=2,
        boost_city="Львів",
        factor=1.5,
        min_turnover=1000.0,
    )(sample_accounts())
    assert isinstance(result, list)
    # id=2,3 (Львів): 2000 * 1.5 = 3000.0; id=1 (Київ): 2500.0
    assert [account["id"] for account in result] == [2, 3]
    assert result[0]["name"] == "Олена Коваль"


def test_empty_and_zero_top_n() -> None:
    """Empty inputs and top_n=0 return empty lists cleanly."""
    assert build_pipeline(top_n=0)(sample_accounts()) == []
    assert build_pipeline(top_n=3)([]) == []
    with pytest.raises(ValueError, match="City factor must be positive"):
        apply_city_factor("Львів", 0.0)
