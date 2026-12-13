"""I/O shell for bank transaction analysis (Variant 8)."""

import time
from typing import Iterable, Mapping, Optional

from core import (
    Transaction,
    TransactionReport,
    compose,
    make_fee_policy,
    make_min_amount_filter,
    make_rate_converter,
    make_transaction_processor,
    stamp_report,
    summarize_by_type,
)


def get_default_rates() -> dict[str, float]:
    """Return a fresh dictionary of default currency exchange rates to UAH."""
    return {
        "UAH": 1.0,
        "USD": 41.5,
        "EUR": 45.0,
    }


def get_sample_transactions() -> list[Transaction]:
    """Return a fresh list of sample bank transactions for demonstration."""
    return [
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
    ]


def render_report(
    report: TransactionReport,
    timestamp: Optional[float] = None,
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
    by_type = summarize_by_type(report["transactions"])
    type_lines = [f"  {kind}: {net:.2f}" for kind, net in by_type.items()]
    summary = [
        f"Processed count: {report['count']}",
        f"Total converted: {report['total_converted']:.2f}",
        f"Total fees:      {report['total_fees']:.2f}",
        f"Total net:       {report['total_net']:.2f}",
    ]
    if type_lines:
        summary.append("Net by type:")
        summary.extend(type_lines)
    return "\n".join([header, *rows, *summary])


def run(
    transactions: Iterable[Transaction],
    *,
    rates: Optional[Mapping[str, float]] = None,
) -> None:
    """Configure policies, execute pure processing, and print the report."""
    active_rates = rates if rates is not None else get_default_rates()
    percentage_fee = make_fee_policy(rate=0.02)

    def add_fixed_surcharge(fee: float) -> float:
        return fee + 5.0

    processor = make_transaction_processor(
        convert_rate=make_rate_converter(active_rates),
        calculate_fee=compose(add_fixed_surcharge, percentage_fee),
        accept_amount=make_min_amount_filter(min_amount=1000.0),
        target_currency="UAH",
    )
    report = processor(transactions)
    stamped_report, ts = stamp_report(report, time.time)
    print(render_report(stamped_report, timestamp=ts))


if __name__ == "__main__":
    run(get_sample_transactions())
