# Лабораторна робота №2 — варіант 8

**Виконав:** Носов Артур Олександрович (група ФЕП-22с)  
**Тема:** Функції вищого порядку, lambda та композиція.  
**Предметна область:** банківські рахунки клієнтів.

## Призначення

Програма зчитує список банківських рахунків із JSON, нормалізує імена, обчислює оборот за транзакціями, застосовує коефіцієнт підсилення до клієнтів заданого міста, відбирає рахунки за мінімальним оборотом та формує рейтинг Top-N. Початкові записи не змінюються: кожна трансформація створює новий словник.

## Структура проєкту

```text
Lab_02/
├── main.py
├── core.py
├── app.py
├── README.md
├── ASSIGNMENT.md
├── requirements.txt
├── pyproject.toml
├── sample_data.json
├── tests/
│   └── test_core.py
└── report/
    └── lab2.pdf
```

## Запуск (Windows PowerShell)

Перейдіть у папку `Lab_02`:

```powershell
cd Lab_02
python main.py --data sample_data.json --top 3
```

Також можна запустити CLI-модуль безпосередньо:

```powershell
python app.py --data sample_data.json --top 3
```

Приклад із власними параметрами:

```powershell
python main.py --data sample_data.json --top 4 --boost-city "Львів" --factor 1.25 --min-turnover 1500
```

## Параметри

| Параметр | Призначення | Значення за замовчуванням |
|---|---|---:|
| `--data` | Шлях до JSON-файлу | `sample_data.json` |
| `--top` | Кількість записів у рейтингу | `5` |
| `--boost-city` | Місто, для якого застосовується коефіцієнт | `Львів` |
| `--factor` | Коефіцієнт підсилення обороту | `1.1` |
| `--min-turnover` | Мінімальний поріг обороту | `1000.0` |

## Логіка обчислень

1. `normalize_names()` нормалізує імена клієнтів у Title Case.
2. `with_turnover()` обчислює `turnover` як суму списку `transactions`.
3. `apply_city_factor()` множить `turnover` на `factor` для вибраного міста.
4. `only_above_min_turnover()` залишає рахунки з оборотом не нижче порога.
5. `sort_and_take()` сортує за `turnover` за спаданням, а при рівності — за `id` за зростанням, після чого бере Top-N.
6. `reduce_stats()` окремо обчислює кількість записів (`count`), сумарний оборот (`turnover`) і середній оборот (`avg_turnover`).

## Перевірки якості

```powershell
pytest -q
black --check .
ruff check .
mypy core.py app.py main.py tests
```
