# Вимоги варіанта 8 та відповідність

- Предметна область: музичний каталог; поля `title`, `artist`, `genre`, `duration`, `plays`.
- Очищення рядків, фільтрація за жанром, ранжування за `plays` (спадання) та `title` (зростання), Top-N — `pipeline.py`.
- `pipeline` реалізовано через `functools.reduce`; `partial` застосовано для етапів `map`/`filter`/`sorted`/`take_top` і фільтра жанру.
- `load_tracks` через `singledispatch`: `str`, `Path`, відкритий файл `io.TextIOBase`, `list`; підтримка JSON і CSV.
- `TrackRank` з `@total_ordering`, `__eq__`, `__lt__`, повертає `NotImplemented` для чужих типів.
- Використано `itemgetter`, `attrgetter`, `methodcaller` із модуля `operator`.
- pytest-тести охоплюють функції конвеєра, джерела даних, валідацію та всі операції порівняння.
