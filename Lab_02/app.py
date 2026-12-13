"""CLI-оболонка для демонстрації лабораторної роботи №2 (Варіант 8)."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import cast

from core import Account, build_pipeline, reduce_stats


def load_accounts(path: Path) -> list[Account]:
    """Зчитує записи банківських рахунків із JSON-файлу."""
    with path.open("r", encoding="utf-8") as source:
        data = json.load(source)

    if not isinstance(data, list):
        raise ValueError("JSON повинен містити список рахунків.")

    accounts: list[Account] = []
    for item in data:
        if not isinstance(item, dict):
            raise ValueError("Кожен запис має бути JSON-об'єктом.")
        required = {"id", "name", "city", "transactions"}
        if not required.issubset(item):
            raise ValueError(f"У записі відсутні поля: {required - set(item)}")
        if not isinstance(item["transactions"], list):
            raise ValueError("Поле transactions повинно бути списком.")
        accounts.append(cast(Account, item))
    return accounts


def main() -> None:
    """Точка входу CLI-програми аналізу банківських рахунків."""
    parser = argparse.ArgumentParser(
        description="Аналіз оборотів банківських рахунків клієнтів."
    )
    parser.add_argument(
        "--data",
        type=Path,
        default=Path(__file__).with_name("sample_data.json"),
    )
    parser.add_argument(
        "--top",
        type=int,
        default=5,
        help="Кількість записів у рейтингу",
    )
    parser.add_argument("--boost-city", default="Львів")
    parser.add_argument("--factor", type=float, default=1.1)
    parser.add_argument("--min-turnover", type=float, default=1000.0)
    args = parser.parse_args()

    accounts = load_accounts(args.data)
    pipeline = build_pipeline(
        top_n=args.top,
        boost_city=args.boost_city,
        factor=args.factor,
        min_turnover=args.min_turnover,
    )
    result = pipeline(accounts)

    print("\nРЕЙТИНГ БАНКІВСЬКИХ РАХУНКІВ")
    print("-" * 70)
    print(f"{'Місце':<7}{'ID':<6}{'Клієнт':<26}{'Місто':<14}{'Оборот':>14}")
    print("-" * 70)
    for place, account in enumerate(result, start=1):
        print(
            f"{place:<7}{account['id']:<6}{account['name']:<26}"
            f"{account['city']:<14}{account.get('turnover', 0.0):>14.2f}"
        )

    stats = reduce_stats(result)
    print("\nЗАГАЛЬНА СТАТИСТИКА ДЛЯ СФОРМОВАНОГО TOP-N")
    print(f"Кількість рахунків: {int(stats['count'])}")
    print(f"Сумарний оборот: {stats['turnover']:.2f}")
    print(f"Середній оборот: {stats['avg_turnover']:.2f}")


if __name__ == "__main__":
    main()
