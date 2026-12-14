"""Тести для ADT-моделі файлової системи (Lab 8, Варіант 8)."""

from __future__ import annotations

from dataclasses import FrozenInstanceError

import pytest

from evaluator import count_files, find_by_name, total_size
from main import build_sample_tree
from model import Directory, File, FileSystemError, Link
from pretty import format_renderable_badge, render_tree


def test_file_and_link_sizes_and_counts() -> None:
    file_node = File("notes.txt", 512, "r")
    link_node = Link("alias.txt", "notes.txt", "soft")
    assert total_size(file_node) == 512
    assert total_size(link_node) == 0
    assert count_files(file_node) == 1
    assert count_files(link_node) == 0


def test_nested_directory_size_and_file_count() -> None:
    tree = build_sample_tree()
    assert total_size(tree) == 1200 + 4800 + 2100 + 3400
    assert count_files(tree) == 4


def test_empty_directory() -> None:
    empty = Directory("empty")
    assert total_size(empty) == 0
    assert count_files(empty) == 0
    assert render_tree(empty) == "+ empty/ (rwx)"


def test_render_tree_and_protocol() -> None:
    tree = Directory(
        "root",
        children=(
            File("a.txt", 10, "r"),
            Link("l", "a.txt", "hard"),
        ),
    )
    rendered = render_tree(tree)
    assert rendered == "\n".join(
        [
            "+ root/ (rwx)",
            "  - a.txt (10 B, r)",
            "  @ l -> a.txt [hard]",
        ]
    )
    assert format_renderable_badge(File("x.py", 5, "rw")) == "[x.py] x.py (5 B, rw)"


def test_find_by_name() -> None:
    tree = build_sample_tree()
    assert find_by_name(tree, "core.py") == ("project/src/core.py",)
    assert find_by_name(tree, "missing.txt") == ()


def test_nodes_are_immutable() -> None:
    node = File("data.bin", 100)
    with pytest.raises(FrozenInstanceError):
        node.size = 200  # type: ignore[misc]


def test_validation_errors() -> None:
    with pytest.raises(FileSystemError):
        File("   ", 10)
    with pytest.raises(FileSystemError):
        File("bad.txt", -1)
    with pytest.raises(FileSystemError):
        Link("shortcut", "")
    with pytest.raises(FileSystemError):
        Directory("")
