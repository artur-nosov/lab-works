# Лабораторна робота №5 — варіант 8
## Лінивий аналіз логів (генератори та itertools)

Програма реалізує лінивий потоковий аналіз рядків журналу без завчасної матеріалізації всього потоку в пам'яті.

### Реалізовані засоби (`streams.py`)
- Генератори `log_stream`, `filter_log_levels`, `first_alert_windows`, `numbered_alerts`, `prefix_error_counts`, `logs_before_fatal`, `logs_after_boot`.
- Інструменти `itertools`: `islice`, `accumulate`, `count`, `takewhile`, `dropwhile`.
- Універсальні утиліти: `take(n, source)`, `drop(n, source)`, `sliding_window(source, k)`.

### Запуск і перевірки
```powershell
python main.py
pytest -q
mypy .
black --check .
ruff check .
```

**Виконав:** Носов Артур Олександрович (група ФЕП-22с)
