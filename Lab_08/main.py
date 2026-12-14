"""Демонстраційний запуск для лабораторної роботи №8, варіант 8 (Файлова система)."""

from __future__ import annotations

from evaluator import count_files, find_by_name, total_size
from model import Directory, File, Link
from pretty import format_renderable_badge, render_tree


def build_sample_tree() -> Directory:
    """Створює вкладене дерево файлової системи для демонстрації."""
    return Directory(
        name="project",
        children=(
            File("README.md", 1200, "r"),
            Directory(
                name="src",
                children=(
                    File("core.py", 4800, "rw"),
                    File("app.py", 2100, "rw"),
                    Link("latest_core", "src/core.py", "soft"),
                ),
            ),
            Directory(
                name="tests",
                children=(
                    File("test_core.py", 3400, "r"),
                    Directory(name="empty_dir", children=()),
                ),
            ),
        ),
    )


def main() -> None:
    """Виводить дерево файлової системи, загальний розмір та статистику."""
    root = build_sample_tree()
    print("=== Лабораторна робота 8 — варіант 8 (Файлова система) ===")
    print("Корінь:", format_renderable_badge(root))
    print("\nДерево каталогів:")
    print(render_tree(root))
    print(f"\nЗагальний розмір файлів: {total_size(root)} B")
    print(f"Кількість файлів:        {count_files(root)}")
    print(f"Пошук 'core.py':         {find_by_name(root, 'core.py')}")


if __name__ == "__main__":
    main()
