# Лабораторна робота №8 — варіант 8
## Алгебраїчні типи даних “по-Python’івськи” (Файлова система)

### Опис моделі (`model.py`)
- Незмінні `@dataclass(frozen=True)` вузли: `File`, `Directory`, `Link`.
- Рекурсивний тип `FSNode: TypeAlias = Union[File, Directory, Link]`.
- `Literal`: `Permission = Literal["r", "rw", "rx", "rwx"]` і `LinkKind = Literal["soft", "hard"]`.
- `Protocol`: структурний інтерфейс `Renderable` (`name`, `label()`).

### Операції (`evaluator.py`, `pretty.py`)
- `total_size(node)`, `count_files(node)`, `find_by_name(node, target_name)` через рекурсивний `match/case` та `assert_never`.
- `render_tree(node)` і `format_renderable_badge(item)` для текстового відображення дерева.

### Запуск і перевірки
```powershell
python main.py
pytest -q
mypy --strict .
black --check .
ruff check .
```

**Виконав:** Носов Артур Олександрович (група ФЕП-22с)
