# Лабораторна робота №1. Основи функціонального програмування у Python

**Виконав:** Носов Артур Олександрович (група ФЕП-22с)  
**Варіант:** 8 — *Аналіз банківських транзакцій*

## Опис варіанта та функціональні вимоги

- **Вхідні дані:** банківські транзакції (`id`, `tx_type`, `amount`, `currency`, `status`).
- **Основне завдання:** відібрати успішні (`status == "success"`) транзакції, конвертувати суму у цільову валюту за заданим курсом, відфільтрувати за мінімальним порогом суми та застосувати комісію.
- **Функціональні принципи та вимоги:**
  - Чисте розрахункове ядро (`core.py`) без глобального стану, без `print` та без мутацій вхідних структур (завжди створюються нові об'єкти `ProcessedTransaction` і `TransactionReport`).
  - Політики курсу (`RateFn`), комісії (`FeeFn`) та фільтрації мінімальної суми (`FilterFn`) передаються через `typing.Callable` у функцію вищого порядку `make_transaction_processor`.
  - Реалізовано додаткові функціональні вправи з методички: композицію функцій `compose`, фабрику множників `make_multiplier`, чисті трансформації списків (`filter_successful_transactions`, `filter_by_type`, `extract_net_amounts`, `summarize_by_type`) та ін'єкцію залежності часу `stamp_report(report, now)`.
  - Увесь I/O (`print`, `time.time`, фабрики демонстраційних даних) винесено в оболонку `app.py`.

## Структура проєкту

```text
lab01/
├── README.md
├── pyproject.toml
├── requirements.txt
├── core.py            # чисті функції, TypedDict-моделі та фабрики політик
├── app.py             # оболонка побічних ефектів (I/O, форматування звіту)
├── report/
│   └── report.pdf     # звіт з лабораторної роботи
└── tests/
    └── test_core.py   # pytest-тести референтної прозорості, відсутності мутацій і Callable-політик
```

## Налаштування середовища та запуск

```powershell
cd lab01
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Запуск програми:

```powershell
.\.venv\Scripts\python.exe app.py
```

Запуск тестів, перевірки типів, форматування та лінтера:

```powershell
.\.venv\Scripts\python.exe -m pytest -v
.\.venv\Scripts\python.exe -m mypy .
.\.venv\Scripts\python.exe -m black --check .
.\.venv\Scripts\python.exe -m ruff check .
```
