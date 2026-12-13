"""I/O shell for bank transaction analysis (Variant 8)."""

from core import ProcessingSummary, Transaction, create_default_processor


def get_sample_transactions() -> list[Transaction]:
    """Return demonstration bank transactions."""
    return [
        Transaction(
            id=1,
            tx_type="payment",
            amount=120.0,
            currency="USD",
            status="success",
        ),
        Transaction(
            id=2,
            tx_type="transfer",
            amount=800.0,
            currency="UAH",
            status="success",
        ),
        Transaction(
            id=3,
            tx_type="withdrawal",
            amount=250.0,
            currency="EUR",
            status="failed",
        ),
        Transaction(
            id=4,
            tx_type="deposit",
            amount=100.0,
            currency="EUR",
            status="success",
        ),
        Transaction(
            id=5,
            tx_type="payment",
            amount=50.0,
            currency="USD",
            status="pending",
        ),
        Transaction(
            id=6,
            tx_type="payment",
            amount=2500.0,
            currency="UAH",
            status="success",
        ),
    ]


def render_report(result: ProcessingSummary) -> None:
    """Print the formatted bank transaction report to stdout."""
    print("\n" + "=" * 55)
    print("          АНАЛІЗ БАНКІВСЬКИХ ТРАНЗАКЦІЙ")
    print("=" * 55)

    print(f"\nОброблено транзакцій: {result['count']}")
    print(f"Сума після конвертації: {result['total_converted']:.2f} UAH")
    print(f"Загальна комісія: {result['total_fees']:.2f} UAH")
    print(f"Чиста сума: {result['total_net']:.2f} UAH")

    print("\nДетальні результати:")
    print("-" * 55)

    for tx in result["results"]:
        print(f"\nID: {tx['id']}")
        print(f"Тип: {tx['tx_type']}")
        print(f"Сума: {tx['amount']:.2f} {tx['currency']}")
        print(f"Конвертовано: {tx.get('converted_amount', 0.0):.2f} UAH")
        print(f"Комісія: -{tx.get('fee', 0.0):.2f} UAH")
        print(f"До зарахування: {tx.get('net_amount', 0.0):.2f} UAH")

    print("\n" + "=" * 55)


def main() -> None:
    """Run the transaction processor and print the report."""
    processor = create_default_processor()
    result = processor(get_sample_transactions())
    render_report(result)


if __name__ == "__main__":
    main()
