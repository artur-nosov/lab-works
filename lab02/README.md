# Лабораторна робота №2. Функції вищого порядку, lambda, композиція

**Виконав:** Носов Артур Олександрович (група ФЕП-22с)  
**Варіант:** 8 — *Банківські рахунки*

## Цілі та опис варіанта

- Побудувати функціональний конвеєр перетворень над списком записів клієнтів банку (`id`, `name`, `city`, `transactions`) без мутації вхідних даних.
- Застосувати функції вищого порядку (`map`, `filter`, `functools.reduce`, `sorted`), анонімні функції `lambda` та композицію функцій (`compose`, `pipe`, `juxt`).
- Етапи конвеєра для варіанта №8:
  1. Нормалізація імені клієнта у Title Case (`normalize_names`).
  2. Обчислення обороту рахунку `turnover = sum(transactions)` (`with_turnover`).
  3. Застосування коефіцієнта підсилення до вибраного міста (`boost_city`).
  4. Фільтрація рахунків за мінімальним порогом обороту (`filter_min_turnover`).
  5. Двоключове сортування: за спаданням `turnover`, а при рівності — за зростанням `id` (`sort_by_turnover_desc`).
  6. Вибір Top-N записів (`take`).
  7. Окрема агрегація через `reduce` (`reduce_stats`): `count`, `turnover`, `avg_turnover`.

## Структура проєкту

```text
lab02/
├── README.md
├── pyproject.toml
├── requirements.txt
├── sample_data.json   # приклад вхідних записів клієнтів
├── core.py            # чистий функціональний конвеєр, compose/pipe/juxt та reduce_stats
├── app.py             # CLI-оболонка (argparse, читання JSON, вивід звіту)
├── report/
│   └── report.pdf     # звіт з лабораторної роботи
└── tests/
    └── test_core.py   # pytest-тести Top-N, відсутності мутацій, агрегації та композиції
```

## Запуск та перевірка

З каталогу `lab02/` (або через віртуальне середовище):

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe app.py --top 3 --boost-city Lviv --factor 1.1 --min-turnover 1000
```

Запуск тестів, статичної перевірки типів, форматування та лінтера:

```powershell
.\.venv\Scripts\python.exe -m pytest -v
.\.venv\Scripts\python.exe -m mypy .
.\.venv\Scripts\python.exe -m black --check .
.\.venv\Scripts\python.exe -m ruff check .
```
