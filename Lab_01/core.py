"""Pure functional core for bank transaction analysis (Variant 8)."""

from typing import Callable, Iterable, TypedDict


class Transaction(TypedDict):
    """Input bank transaction record."""

    id: int
    tx_type: str
    amount: float
    currency: str
    status: str


class TransactionResult(Transaction, total=False):
    """Processed transaction record with converted amount, fee, and net amount."""

    converted_amount: float
    fee: float
    net_amount: float


class ProcessingSummary(TypedDict):
    """Aggregated summary returned by the transaction processor."""

    count: int
    total_converted: float
    total_fees: float
    total_net: float
    results: list[TransactionResult]


RateFn = Callable[[float, str], float]
FeeFn = Callable[[float], float]
MinAmountFn = Callable[[float], bool]


# 1. Конвертація суми у цільову валюту (UAH)
def convert_currency(amount: float, currency: str) -> float:
    """Convert transaction amount into UAH using fixed exchange rates."""
    rates = {
        "UAH": 1.0,
        "USD": 41.5,
        "EUR": 45.0,
    }
    normalized = currency.strip().upper()
    if normalized not in rates:
        raise ValueError(f"Unsupported currency: {currency}")
    return amount * rates[normalized]


# 2. Обчислення комісії за конвертованою сумою
def calculate_fee(converted_amount: float) -> float:
    """Compute commission as 2% of converted amount plus 5.0 UAH fixed fee."""
    return converted_amount * 0.02 + 5.0


# 3. Перевірка мінімального порогу суми
def check_min_amount(converted_amount: float) -> bool:
    """Return True if converted amount meets the minimum 1000.0 UAH threshold."""
    return converted_amount >= 1000.0


# 4. Створення нового запису з результатами без мутації вхідних даних
def create_result(
    transaction: Transaction,
    converted_amount: float,
    fee: float,
    net_amount: float,
) -> TransactionResult:
    """Return a new TransactionResult without mutating the input transaction."""
    return TransactionResult(
        id=transaction["id"],
        tx_type=transaction["tx_type"],
        amount=transaction["amount"],
        currency=transaction["currency"],
        status=transaction["status"],
        converted_amount=converted_amount,
        fee=fee,
        net_amount=net_amount,
    )


# 5. Функція вищого порядку — фабрика обробника
def make_processor(
    *,
    convert_rate: RateFn,
    apply_fee: FeeFn,
    accept_amount: MinAmountFn,
) -> Callable[[Iterable[Transaction]], ProcessingSummary]:
    """Build a pure transaction processor parameterized by Callable policies."""

    def process(transactions: Iterable[Transaction]) -> ProcessingSummary:
        results: list[TransactionResult] = []

        for tx in transactions:
            if tx["status"] != "success":
                continue

            converted = convert_rate(tx["amount"], tx["currency"])
            if not accept_amount(converted):
                continue

            fee = apply_fee(converted)
            net_amount = converted - fee
            results.append(create_result(tx, converted, fee, net_amount))

        total_converted = sum(item.get("converted_amount", 0.0) for item in results)
        total_fees = sum(item.get("fee", 0.0) for item in results)
        total_net = sum(item.get("net_amount", 0.0) for item in results)

        return ProcessingSummary(
            count=len(results),
            total_converted=total_converted,
            total_fees=total_fees,
            total_net=total_net,
            results=results,
        )

    return process


# 6. Створення стандартного обробника
def create_default_processor() -> Callable[[Iterable[Transaction]], ProcessingSummary]:
    """Create the default bank transaction processor."""
    return make_processor(
        convert_rate=convert_currency,
        apply_fee=calculate_fee,
        accept_amount=check_min_amount,
    )
