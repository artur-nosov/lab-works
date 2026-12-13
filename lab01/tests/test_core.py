"""Unit tests for the pure functional core (Variant 8)."""

from collections.abc import Callable
from copy import deepcopy

import pytest

from core import (
    Transaction,
    compose,
    make_rate_converter,
    make_transaction_processor,
    process_transactions_pure,
    stamp_report,
)


@pytest.fixture
def sample_transactions() -> list[Transaction]:
    """Return representative transactions across currencies and statuses."""
    return [
        Transaction(
            id=1,
            tx_type="payment",
            amount=100.0,
            currency="USD",
            status="success",
        ),
        Transaction(
            id=2,
            tx_type="transfer",
            amount=500.0,
            currency="UAH",
            status="success",
        ),
        Transaction(
            id=3,
            tx_type="withdrawal",
            amount=200.0,
            currency="EUR",
            status="failed",
        ),
        Transaction(
            id=4,
            tx_type="deposit",
            amount=50.0,
            currency="EUR",
            status="success",
        ),
        Transaction(
            id=5,
            tx_type="payment",
            amount=300.0,
            currency="USD",
            status="pending",
        ),
        Transaction(
            id=6,
            tx_type="transfer",
            amount=1500.0,
            currency="UAH",
            status="cancelled",
        ),
    ]


def test_referential_transparency(sample_transactions: list[Transaction]) -> None:
    """Identical inputs and policies always yield identical outputs."""
    rates = {"UAH": 1.0, "USD": 40.0, "EUR": 45.0}
    r1 = process_transactions_pure(
        sample_transactions,
        rates=rates,
        fee_rate=0.02,
        min_amount=1000.0,
        fixed_fee=10.0,
    )
    r2 = process_transactions_pure(
        sample_transactions,
        rates=rates,
        fee_rate=0.02,
        min_amount=1000.0,
        fixed_fee=10.0,
    )
    assert r1 == r2

    processor = make_transaction_processor(
        convert_rate=make_rate_converter(rates),
        calculate_fee=lambda amount: amount * 0.02 + 10.0,
        accept_amount=lambda amount: amount >= 1000.0,
    )
    assert processor(sample_transactions) == processor(sample_transactions)


def test_no_mutation(sample_transactions: list[Transaction]) -> None:
    """Input lists, dicts, and rate mappings are never mutated."""
    original = deepcopy(sample_transactions)
    rates = {"UAH": 1.0, "USD": 40.0, "EUR": 45.0}
    converter = make_rate_converter(rates)

    report = process_transactions_pure(
        sample_transactions,
        rates=rates,
        fee_rate=0.05,
        min_amount=0.0,
    )

    assert sample_transactions == original

    # Mutating returned records must not affect the original input.
    report["transactions"][0]["amount"] = -999.0
    assert sample_transactions == original

    # Mutating the external rates dict after creating converter must not affect it.
    rates["USD"] = 999.0
    assert converter(10.0, "USD") == pytest.approx(400.0)


def test_callable_policies_calculation(
    sample_transactions: list[Transaction],
) -> None:
    """Custom Callable policies compute converted amounts, fees, and totals."""
    rate_table = {"UAH": 1.0, "USD": 40.0, "EUR": 45.0}

    def convert_rate(amount: float, currency: str) -> float:
        return amount * rate_table[currency]

    def calculate_fee(amount: float) -> float:
        return amount * 0.02 + 5.0

    def accept_amount(amount: float) -> bool:
        return amount >= 1000.0

    processor = make_transaction_processor(
        convert_rate=convert_rate,
        calculate_fee=calculate_fee,
        accept_amount=accept_amount,
        target_currency="UAH",
    )
    report = processor(sample_transactions)

    # Successful >= 1000 UAH:
    # id=1: 100 USD * 40 = 4000 UAH -> fee = 85.0, net = 3915.0
    # id=2: 500 UAH * 1 = 500 UAH -> filtered out (< 1000)
    # id=4: 50 EUR * 45 = 2250 UAH -> fee = 50.0, net = 2200.0
    assert report["count"] == 2
    assert [tx["id"] for tx in report["transactions"]] == [1, 4]
    assert report["total_converted"] == pytest.approx(6250.0)
    assert report["total_fees"] == pytest.approx(135.0)
    assert report["total_net"] == pytest.approx(6115.0)
    assert report["transactions"][0]["net_amount"] == pytest.approx(3915.0)
    assert report["transactions"][1]["fee"] == pytest.approx(50.0)
    assert report["transactions"][0]["target_currency"] == "UAH"


def test_swapping_policies(sample_transactions: list[Transaction]) -> None:
    """Swapping Callable policies alters filtering and fee calculations."""
    converter = make_rate_converter({"UAH": 1.0, "USD": 40.0, "EUR": 45.0})

    low_threshold_processor = make_transaction_processor(
        convert_rate=converter,
        calculate_fee=lambda amount: amount * 0.01,
        accept_amount=lambda amount: amount >= 400.0,
    )
    high_fee_processor = make_transaction_processor(
        convert_rate=converter,
        calculate_fee=lambda amount: amount * 0.10,
        accept_amount=lambda amount: amount >= 3000.0,
    )

    r_low = low_threshold_processor(sample_transactions)
    r_high = high_fee_processor(sample_transactions)

    assert r_low["count"] == 3
    assert r_high["count"] == 1
    assert r_high["transactions"][0]["id"] == 1
    assert r_high["total_fees"] == pytest.approx(400.0)


def test_filters_only_successful_transactions(
    sample_transactions: list[Transaction],
) -> None:
    """Transactions with failed, pending, or cancelled status are excluded."""
    processor = make_transaction_processor(
        convert_rate=make_rate_converter({"UAH": 1.0, "USD": 40.0, "EUR": 45.0}),
        calculate_fee=lambda amount: 0.0,
        accept_amount=lambda amount: amount >= 0.0,
    )
    report = processor(sample_transactions)

    assert [tx["id"] for tx in report["transactions"]] == [1, 2, 4]
    assert all(tx["status"] == "success" for tx in report["transactions"])


def test_compose_functions() -> None:
    """compose combines two functions as f(g(x))."""

    def base_fee(amount: float) -> float:
        return amount * 0.02

    def add_surcharge(fee: float) -> float:
        return fee + 15.0

    def round_2(value: float) -> float:
        return round(value, 2)

    combined_fee: Callable[[float], float] = compose(
        round_2, compose(add_surcharge, base_fee)
    )
    assert combined_fee(1234.56) == pytest.approx(39.69)


def test_stamp_report_injected_clock(sample_transactions: list[Transaction]) -> None:
    """stamp_report uses the injected clock Callable without real clock I/O."""
    report = process_transactions_pure(
        sample_transactions,
        rates={"UAH": 1.0, "USD": 40.0, "EUR": 45.0},
        fee_rate=0.02,
        min_amount=1000.0,
    )
    stamped, ts = stamp_report(report, lambda: 1700000000.5)
    assert stamped == report
    assert ts == pytest.approx(1700000000.5)


def test_empty_transactions_and_unknown_currency() -> None:
    """Empty input produces zero totals; unknown currency raises ValueError."""
    rates = {"UAH": 1.0, "USD": 40.0}
    empty_report = process_transactions_pure(
        [],
        rates=rates,
        fee_rate=0.02,
        min_amount=100.0,
    )
    assert empty_report == {
        "count": 0,
        "total_converted": 0.0,
        "total_fees": 0.0,
        "total_net": 0.0,
        "transactions": [],
    }

    bad_tx = [
        Transaction(
            id=99,
            tx_type="payment",
            amount=100.0,
            currency="GBP",
            status="success",
        )
    ]
    with pytest.raises(ValueError, match="Unsupported currency: GBP"):
        process_transactions_pure(
            bad_tx,
            rates=rates,
            fee_rate=0.02,
            min_amount=0.0,
        )
