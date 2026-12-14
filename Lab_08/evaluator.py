"""Чисті рекурсивні функції аналізу дерева файлової системи через match/case."""

from __future__ import annotations

from typing import assert_never

from model import Directory, File, FSNode, Link


def total_size(node: FSNode) -> int:
    """Обчислює сумарний розмір файлів у дереві (посилання мають розмір 0)."""
    match node:
        case File(size=size):
            return size
        case Link():
            return 0
        case Directory(children=children):
            return sum(total_size(child) for child in children)
    assert_never(node)


def count_files(node: FSNode) -> int:
    """Підраховує кількість файлів у дереві файлової системи."""
    match node:
        case File():
            return 1
        case Link():
            return 0
        case Directory(children=children):
            return sum(count_files(child) for child in children)
    assert_never(node)


def find_by_name(node: FSNode, target_name: str) -> tuple[str, ...]:
    """Повертає кортеж шляхів усіх вузлів, чия назва збігається з target_name."""

    def _walk(current: FSNode, prefix: str) -> tuple[str, ...]:
        path = f"{prefix}/{current.name}" if prefix else current.name
        matched = (path,) if current.name == target_name else ()
        match current:
            case File() | Link():
                return matched
            case Directory(children=children):
                nested = tuple(
                    found for child in children for found in _walk(child, path)
                )
                return matched + nested
        assert_never(current)

    return _walk(node, "")
