"""I/O shell for bank transaction analysis (Variant 8)."""

import time
from collections.abc import Iterable

from core import (
    Transaction,
    TransactionReport,
    make_fee_policy,
    make_min_amount_filter,
    make_rate_converter,
    make_transaction_processor,
    stamp_report,
)

DEFAULT_RATES: dict[str, float] = {
    "UAH": 1.0,
    "USD": 41.5,
    "EUR": 45.0,
}

SAMPLE_TRANSACTIONS: tuple[Transaction, ...] = (
    Transaction(
        id=101,
        tx_type="payment",
        amount=120.0,
        currency="USD",
        status="success",
    ),
    Transaction(
        id=102,
        tx_type="transfer",
        amount=800.0,
        currency="UAH",
        status="success",
    ),
    Transaction(
        id=103,
        tx_type="withdrawal",
        amount=250.0,
        currency="EUR",
        status="failed",
    ),
    Transaction(
        id=104,
        tx_type="deposit",
        amount=100.0,
        currency="EUR",
        status="success",
    ),
    Transaction(
        id=105,
        tx_type="payment",
        amount=50.0,
        currency="USD",
        status="pending",
    ),
    Transaction(
        id=106,
        tx_type="transfer",
        amount=3000.0,
        currency="UAH",
        status="cancelled",
    ),
    Transaction(
        id=107,
        tx_type="payment",
        amount=2500.0,
        currency="UAH",
        status="success",
    ),
)


def render_report(
    report: TransactionReport,
    timestamp: float | None = None,
) -> str:
    """Format a TransactionReport as a human-readable multi-line string."""
    header = (
        f"=== Bank Transaction Report (ts={timestamp:.2f}) ==="
        if timestamp is not None
        else "=== Bank Transaction Report ==="
    )
    rows = [
        (
            f"  #{tx['id']} [{tx['tx_type']}] "
            f"{tx['amount']:.2f} {tx['currency']} -> "
            f"{tx['converted_amount']:.2f} {tx['target_currency']} | "
            f"fee: {tx['fee']:.2f} | net: {tx['net_amount']:.2f}"
        )
        for tx in report["transactions"]
    ]
    summary = [
        f"Processed count: {report['count']}",
        f"Total converted: {report['total_converted']:.2f}",
        f"Total fees:      {report['total_fees']:.2f}",
        f"Total net:       {report['total_net']:.2f}",
    ]
    return "\n".join([header, *rows, *summary])


def run(transactions: Iterable[Transaction]) -> None:
    """Configure policies, execute pure processing, and print the report."""
    processor = make_transaction_processor(
        convert_rate=make_rate_converter(DEFAULT_RATES),
        calculate_fee=make_fee_policy(rate=0.02, fixed_fee=5.0),
        accept_amount=make_min_amount_filter(min_amount=1000.0),
        target_currency="UAH",
    )
    report = processor(transactions)
    stamped_report, ts = stamp_report(report, time.time)
    print(render_report(stamped_report, timestamp=ts))


if __name__ == "__main__":
    run(SAMPLE_TRANSACTIONS)
