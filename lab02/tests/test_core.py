"""Unit tests for the pure functional pipeline and CLI shell (Lab 2, Variant 8)."""

from __future__ import annotations

from copy import deepcopy
from pathlib import Path
from typing import Iterable, List

import pytest

from app import main as app_main
from core import (
    Record,
    boost_city,
    build_pipeline,
    compose,
    filter_min_turnover,
    juxt,
    normalize_names,
    pipe,
    reduce_stats,
    sort_by_turnover_desc,
    take,
    with_turnover,
)


@pytest.fixture
def sample_accounts() -> List[Record]:
    """Return representative bank accounts with ties and varied cities."""
    return [
        Record(
            id=201,
            name="  olena kovalenko ",
            city="Lviv",
            transactions=[1000.0, 1000.0],
        ),
        Record(
            id=202,
            name="taras shevchenko",
            city="Kyiv",
            transactions=[1500.0, 1000.0],
        ),
        Record(
            id=203,
            name="iryna melnyk",
            city="Lviv",
            transactions=[1200.0, 800.0],
        ),
        Record(
            id=204,
            name="bohdan savchuk",
            city="Odesa",
            transactions=[400.0, 300.0],
        ),
        Record(
            id=205,
            name="dmytro hnatyuk",
            city="Kyiv",
            transactions=[1700.0, 1500.0],
        ),
    ]


def test_top_n_and_two_key_sorting(sample_accounts: List[Record]) -> None:
    """Pipeline ranks by descending turnover and breaks ties by ascending id."""
    pipeline = build_pipeline(
        top_n=3,
        city="Lviv",
        factor=1.1,
        min_turnover=1000.0,
    )
    result = pipeline(sample_accounts)

    # Expected turnovers after 1.1x Lviv boost:
    # id=205 (Kyiv): 3200.0
    # id=202 (Kyiv): 2500.0
    # id=201 (Lviv): 2000.0 * 1.1 = 2200.0
    # id=203 (Lviv): 2000.0 * 1.1 = 2200.0  (tie with 201 -> 201 comes first)
    # id=204 (Odesa): 700.0 (filtered out < 1000.0)
    top_4 = build_pipeline(
        top_n=4,
        city="Lviv",
        factor=1.1,
        min_turnover=1000.0,
    )(sample_accounts)

    assert [r["id"] for r in result] == [205, 202, 201]
    assert [r["id"] for r in top_4] == [205, 202, 201, 203]
    assert result[2]["turnover"] == pytest.approx(2200.0)


def test_no_mutation(sample_accounts: List[Record]) -> None:
    """Pipeline never mutates input list, record dicts, or inner transaction lists."""
    original = deepcopy(sample_accounts)
    pipeline = build_pipeline(
        top_n=3,
        city="Lviv",
        factor=1.25,
        min_turnover=500.0,
    )
    result = pipeline(sample_accounts)

    assert sample_accounts == original
    assert all("turnover" not in rec for rec in sample_accounts)

    result[0]["name"] = "MUTATED"
    result[0]["transactions"].append(99999.0)
    assert sample_accounts == original


def test_reduce_stats_aggregation(sample_accounts: List[Record]) -> None:
    """reduce_stats computes count, total turnover, and average turnover."""
    top_3 = build_pipeline(
        top_n=3,
        city="Lviv",
        factor=1.1,
        min_turnover=1000.0,
    )(sample_accounts)
    stats = reduce_stats(top_3)

    assert stats["count"] == 3
    assert stats["turnover"] == pytest.approx(3200.0 + 2500.0 + 2200.0)
    assert stats["avg_turnover"] == pytest.approx((3200.0 + 2500.0 + 2200.0) / 3)

    empty_stats = reduce_stats([])
    assert empty_stats == {"count": 0, "turnover": 0.0, "avg_turnover": 0.0}


def test_compose_and_pipe_equivalence(sample_accounts: List[Record]) -> None:
    """compose (right-to-left) and pipe (left-to-right) produce identical results."""
    composed = compose(
        take(2),
        sort_by_turnover_desc(),
        filter_min_turnover(1000.0),
        boost_city("Lviv", 1.1),
        with_turnover(),
        normalize_names(),
    )
    piped = pipe(
        normalize_names(),
        with_turnover(),
        boost_city("Lviv", 1.1),
        filter_min_turnover(1000.0),
        sort_by_turnover_desc(),
        take(2),
    )
    assert list(composed(sample_accounts)) == list(piped(sample_accounts))


def test_juxt_combinator(sample_accounts: List[Record]) -> None:
    """juxt evaluates multiple functions on the same processed sequence."""
    processed = list(
        pipe(
            normalize_names(),
            with_turnover(),
            sort_by_turnover_desc(),
        )(sample_accounts)
    )

    def count_records(recs: Iterable[Record]) -> int:
        return len(list(recs))

    summary_fn = juxt(count_records, reduce_stats)
    total_len, stats = summary_fn(processed)
    assert total_len == 5
    assert isinstance(stats, dict)
    assert stats["count"] == 5


def test_boost_city_and_min_turnover_filter(
    sample_accounts: List[Record],
) -> None:
    """City boost applies case-insensitively and min_turnover filters accurately."""
    boosted = list(
        pipe(
            with_turnover(),
            boost_city("  lviv ", 1.5),
            filter_min_turnover(2600.0),
            sort_by_turnover_desc(),
        )(sample_accounts)
    )
    # 205 Kyiv: 3200.0; 201 & 203 Lviv: 2000 * 1.5 = 3000.0; 202 Kyiv: 2500 (out)
    assert [r["id"] for r in boosted] == [205, 201, 203]


def test_normalize_names(sample_accounts: List[Record]) -> None:
    """normalize_names trims whitespace and formats names in Title Case."""
    normalized = list(normalize_names()(sample_accounts))
    assert normalized[0]["name"] == "Olena Kovalenko"
    assert normalized[1]["name"] == "Taras Shevchenko"


def test_validation_and_edge_cases(sample_accounts: List[Record]) -> None:
    """Edge cases and invalid parameters are handled cleanly."""
    assert build_pipeline(top_n=0)(sample_accounts) == []
    assert build_pipeline(top_n=3)([]) == []

    with pytest.raises(ValueError, match="Top-N limit must be non-negative"):
        take(-1)

    with pytest.raises(ValueError, match="Boost factor must be positive"):
        boost_city("Lviv", 0.0)


def test_core_has_no_io(
    sample_accounts: List[Record],
    capsys: pytest.CaptureFixture[str],
) -> None:
    """Pure core transformations and reduce_stats produce no I/O output."""
    result = build_pipeline()(sample_accounts)
    _ = reduce_stats(result)
    captured = capsys.readouterr()
    assert captured.out == ""
    assert captured.err == ""


def test_cli_app_main(capsys: pytest.CaptureFixture[str]) -> None:
    """CLI shell loads sample_data.json, runs pipeline, and prints report."""
    data_path = Path(__file__).resolve().parents[1] / "sample_data.json"
    exit_code = app_main(
        [
            "--data",
            str(data_path),
            "--top",
            "3",
            "--boost-city",
            "Lviv",
            "--factor",
            "1.1",
            "--min-turnover",
            "1000",
        ]
    )
    assert exit_code == 0
    out = capsys.readouterr().out
    assert "Bank Account Turnover Report" in out
    assert "Count:        3" in out
    assert "Avg turnover:" in out
