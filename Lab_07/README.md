# Лабораторна робота №7 — варіант 8
## `functools` та `operator` (Музичний каталог)

### Опис реалізації
- `models.py` — клас `TrackRank` з `@total_ordering` (`__eq__`, `__lt__`, `NotImplemented`).
- `loaders.py` — поліморфне завантаження `load_tracks` через `@singledispatch` для `str`, `Path`, `io.TextIOBase`, `list` із підтримкою JSON та CSV.
- `pipeline.py` — функціональний конвеєр `pipeline` (`functools.reduce`), `partial`, `itemgetter`/`methodcaller` і ранжування треків `clean_and_rank` за `plays` ↓ та `title` ↑.
- `main.py` — демонстрація роботи на `sample_data.json` та `sample_data.csv`.

### Запуск і перевірки
```powershell
python main.py
pytest -q
mypy .
black --check .
ruff check .
```

**Виконав:** Носов Артур Олександрович (група ФЕП-22с)
