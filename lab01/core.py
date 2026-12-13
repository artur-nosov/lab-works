"""Pure functional core for bank transaction analysis (Variant 8)."""

from typing import Callable, Iterable, Mapping, TypedDict, TypeVar

A = TypeVar("A")
B = TypeVar("B")
C = TypeVar("C")


class Transaction(TypedDict):
    """Input bank transaction record."""

    id: int
    tx_type: str
    amount: float
    currency: str
    status: str


class ProcessedTransaction(Transaction):
    """New transaction record enriched with converted amount, fee, and net amount."""

    converted_amount: float
    fee: float
    net_amount: float
    target_currency: str


class TransactionReport(TypedDict):
    """Aggregated summary and processed transactions."""

    count: int
    total_converted: float
    total_fees: float
    total_net: float
    transactions: list[ProcessedTransaction]


RateFn = Callable[[float, str], float]
FeeFn = Callable[[float], float]
FilterFn = Callable[[float], bool]
ProcessorFn = Callable[[Iterable[Transaction]], TransactionReport]
NowFn = Callable[[], float]


def compose(f: Callable[[B], C], g: Callable[[A], B]) -> Callable[[A], C]:
    """Compose two single-argument functions: (f o g)(x) = f(g(x))."""
    return lambda x: f(g(x))


def make_multiplier(k: int) -> Callable[[int], int]:
    """Return a multiplier function that multiplies an integer by k."""
    return lambda x: x * k


def is_successful(tx: Transaction) -> bool:
    """Return True when the transaction completed successfully."""
    return tx["status"].strip().lower() == "success"


def filter_successful_transactions(
    transactions: Iterable[Transaction],
) -> list[Transaction]:
    """Return a new list containing only successful transactions."""
    return list(filter(is_successful, transactions))


def filter_by_type(
    transactions: Iterable[Transaction],
    tx_type: str,
) -> list[Transaction]:
    """Return a new list of transactions matching the given normalized tx_type."""
    normalized = tx_type.strip().lower()
    return [tx for tx in transactions if tx["tx_type"].strip().lower() == normalized]


def convert_amount(tx: Transaction, convert_rate: RateFn) -> float:
    """Convert transaction amount using the supplied rate conversion policy."""
    return convert_rate(tx["amount"], tx["currency"])


def apply_fee(amount: float, calculate_fee: FeeFn) -> tuple[float, float]:
    """Compute fee and resulting net amount using the supplied fee policy."""
    fee = calculate_fee(amount)
    return fee, amount - fee


def with_processed_fields(
    tx: Transaction,
    *,
    converted_amount: float,
    fee: float,
    net_amount: float,
    target_currency: str,
) -> ProcessedTransaction:
    """Return a new ProcessedTransaction record without mutating the input."""
    return ProcessedTransaction(
        id=tx["id"],
        tx_type=tx["tx_type"],
        amount=tx["amount"],
        currency=tx["currency"],
        status=tx["status"],
        converted_amount=converted_amount,
        fee=fee,
        net_amount=net_amount,
        target_currency=target_currency,
    )


def _get_net_amount(tx: ProcessedTransaction) -> float:
    return tx["net_amount"]


def extract_net_amounts(transactions: Iterable[ProcessedTransaction]) -> list[float]:
    """Return a new list of net amounts without mutating input records."""
    return list(map(_get_net_amount, transactions))


def summarize_by_type(
    transactions: Iterable[ProcessedTransaction],
) -> dict[str, float]:
    """Aggregate total net_amount per normalized tx_type into a new dictionary."""
    items = list(transactions)
    tx_types = sorted({tx["tx_type"].strip().lower() for tx in items})
    return {
        kind: sum(
            tx["net_amount"] for tx in items if tx["tx_type"].strip().lower() == kind
        )
        for kind in tx_types
    }


def make_rate_converter(rates: Mapping[str, float]) -> RateFn:
    """Create a currency converter closure from an immutable snapshot of rates."""
    snapshot: dict[str, float] = {}
    for code, rate in rates.items():
        if rate <= 0:
            raise ValueError(f"Exchange rate must be positive for {code}: {rate}")
        snapshot[code.strip().upper()] = rate

    def convert(amount: float, currency: str) -> float:
        normalized = currency.strip().upper()
        if normalized not in snapshot:
            raise ValueError(f"Unsupported currency: {currency}")
        return amount * snapshot[normalized]

    return convert


def make_fee_policy(rate: float, fixed_fee: float = 0.0) -> FeeFn:
    """Create a fee calculation policy combining percentage rate and fixed fee."""
    return lambda amount: amount * rate + fixed_fee


def make_min_amount_filter(min_amount: float) -> FilterFn:
    """Create a threshold predicate accepting amounts >= min_amount."""
    return lambda amount: amount >= min_amount


def make_transaction_processor(
    *,
    convert_rate: RateFn,
    calculate_fee: FeeFn,
    accept_amount: FilterFn,
    target_currency: str = "UAH",
) -> ProcessorFn:
    """Build a pure transaction processor parameterized by Callable policies."""

    def _enrich(tx: Transaction, converted: float) -> ProcessedTransaction:
        fee, net = apply_fee(converted, calculate_fee)
        return with_processed_fields(
            tx,
            converted_amount=converted,
            fee=fee,
            net_amount=net,
            target_currency=target_currency,
        )

    def process(transactions: Iterable[Transaction]) -> TransactionReport:
        successful = filter_successful_transactions(transactions)
        converted_pairs = ((tx, convert_amount(tx, convert_rate)) for tx in successful)
        processed = [
            _enrich(tx, converted)
            for tx, converted in converted_pairs
            if accept_amount(converted)
        ]
        return TransactionReport(
            count=len(processed),
            total_converted=sum(item["converted_amount"] for item in processed),
            total_fees=sum(item["fee"] for item in processed),
            total_net=sum(item["net_amount"] for item in processed),
            transactions=processed,
        )

    return process


def process_transactions_pure(
    transactions: Iterable[Transaction],
    *,
    rates: Mapping[str, float],
    fee_rate: float,
    min_amount: float,
    fixed_fee: float = 0.0,
    target_currency: str = "UAH",
) -> TransactionReport:
    """Process transactions purely with explicit rate, fee, and filter parameters."""
    processor = make_transaction_processor(
        convert_rate=make_rate_converter(rates),
        calculate_fee=make_fee_policy(fee_rate, fixed_fee=fixed_fee),
        accept_amount=make_min_amount_filter(min_amount),
        target_currency=target_currency,
    )
    return processor(transactions)


def stamp_report(
    report: TransactionReport,
    now: NowFn,
) -> tuple[TransactionReport, float]:
    """Attach an externally supplied timestamp without embedding clock I/O."""
    return report, now()
