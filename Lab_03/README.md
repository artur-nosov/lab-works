# Лабораторна робота №3
## Нездатні до змін структури даних (immutability) у Python
**Варіант 8 — Медійний каталог**

### 1. Предметна область
Програма моделює незмінний медійний каталог. Запис `MediaItem` містить ідентифікатор, назву, тип медіа, рік випуску, номер версії, кортеж оцінок (`tuple[Rating, ...]`), множину жанрів (`frozenset[str]`) та словникові метадані (`MappingProxyType`).

### 2. Реалізація незмінної моделі (`model.py`)
- `MediaItem` і `Rating` реалізовані через `@dataclass(frozen=True, slots=True)`.
- Оцінки зберігаються в `tuple`, жанри — у `frozenset`.
- Метадані захищені `MappingProxyType`, а рекурсивна утиліта `freeze(obj)` перетворює вкладені `dict`/`set`/`list` у незмінні структури.
- `MediaItem.__hash__` реалізує хешованість сутності (виключаючи нехешований `MappingProxyType`, щоб об'єкт можна було використовувати в `set`/`dict`).

### 3. Pure update-функції (`core.py`)
Функції `add_rating`, `add_genre`, `create_new_version` і `add_ratings` повертають нові копії через `dataclasses.replace`, конкатенацію кортежів та операції над `frozenset` без мутації вхідного об'єкта.

### 4. Тестування та вимірювання часу
- `tests/test_immutability.py` перевіряє `FrozenInstanceError`, `MappingProxyType`, `freeze()`, відсутність мутацій та хешованість.
- `tests/test_performance.py` порівнює витрати часу між мутабельною моделлю (`baseline.py`) та незмінною моделлю (`core.py`) через `timeit`.

### 5. Запуск і перевірки
```powershell
python main.py
pytest -q --durations=5 -s
mypy .
black --check .
ruff check .
```

### 6. Висновки
Незмінна модель гарантує референтну прозорість, безпечне повторне використання записів і хешованість `MediaItem` за мінімальних накладних витрат на копіювання посилань у `dataclasses.replace`.

**Виконав:** Носов Артур Олександрович (група ФЕП-22с)
