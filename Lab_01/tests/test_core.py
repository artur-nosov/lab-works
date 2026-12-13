"""Unit tests for Lab 1 pure functional core (Variant 8)."""

from copy import deepcopy

import pytest

from core import (
    Transaction,
    calculate_fee,
    check_min_amount,
    convert_currency,
    create_default_processor,
    make_processor,
)


@pytest.fixture
def sample_transactions() -> list[Transaction]:
    """Return representative bank transactions for tests."""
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
    ]


def test_convert_currency() -> None:
    """Currency conversion computes expected UAH values."""
    assert convert_currency(100.0, "USD") == pytest.approx(4150.0)
    assert convert_currency(10.0, "EUR") == pytest.approx(450.0)
    assert convert_currency(500.0, "UAH") == pytest.approx(500.0)


def test_calculate_fee() -> None:
    """Fee policy computes 2% plus 5.0 UAH fixed fee."""
    assert calculate_fee(1000.0) == pytest.approx(25.0)
    assert calculate_fee(0.0) == pytest.approx(5.0)


def test_check_min_amount() -> None:
    """Minimum amount filter accepts >= 1000.0 UAH."""
    assert check_min_amount(1000.0) is True
    assert check_min_amount(999.99) is False


def test_referential_transparency(sample_transactions: list[Transaction]) -> None:
    """Identical inputs always produce identical outputs."""
    processor = create_default_processor()
    result1 = processor(sample_transactions)
    result2 = processor(sample_transactions)
    assert result1 == result2


def test_no_mutation(sample_transactions: list[Transaction]) -> None:
    """Input transaction list and dicts are never mutated."""
    processor = create_default_processor()
    original = deepcopy(sample_transactions)
    processor(sample_transactions)
    assert sample_transactions == original


def test_status_filter(sample_transactions: list[Transaction]) -> None:
    """Only successful transactions above min amount are processed."""
    processor = create_default_processor()
    result = processor(sample_transactions)
    assert result["count"] == 2
    assert [tx["id"] for tx in result["results"]] == [1, 4]


def test_callable_policies(sample_transactions: list[Transaction]) -> None:
    """Custom Callable policies control conversion, fee, and threshold."""
    processor = make_processor(
        convert_rate=lambda amount, currency: amount
        * (40.0 if currency == "USD" else 1.0),
        apply_fee=lambda amount: amount * 0.05,
        accept_amount=lambda amount: amount >= 400.0,
    )
    result = processor(sample_transactions)
    rows = result["results"]
    assert result["count"] == 2
    assert rows[0]["converted_amount"] == pytest.approx(4000.0)
    assert rows[0]["fee"] == pytest.approx(200.0)
    assert rows[0]["net_amount"] == pytest.approx(3800.0)


def test_new_result_does_not_modify_original(
    sample_transactions: list[Transaction],
) -> None:
    """Processed records are new dicts isolated from the original input."""
    processor = create_default_processor()
    result = processor(sample_transactions)
    assert "net_amount" not in sample_transactions[0]
    assert "net_amount" in result["results"][0]


def test_empty_transactions() -> None:
    """Empty input returns zero totals and empty results."""
    processor = create_default_processor()
    result = processor([])
    assert result["count"] == 0
    assert result["total_converted"] == 0.0
    assert result["total_fees"] == 0.0
    assert result["total_net"] == 0.0
    assert result["results"] == []


def test_unknown_currency_raises() -> None:
    """Unsupported currency raises ValueError."""
    processor = create_default_processor()
    bad = [
        Transaction(
            id=99,
            tx_type="payment",
            amount=100.0,
            currency="GBP",
            status="success",
        )
    ]
    with pytest.raises(ValueError, match="Unsupported currency: GBP"):
        processor(bad)
