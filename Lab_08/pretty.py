"""Текстове представлення дерева файлової системи через match/case і Protocol."""

from __future__ import annotations

from typing import assert_never

from model import Directory, File, FSNode, Link, Renderable


def format_renderable_badge(item: Renderable) -> str:
    """Використовує структурний контракт Renderable (Protocol) для заголовка."""
    return f"[{item.name}] {item.label()}"


def render_tree(node: FSNode, indent: int = 0) -> str:
    """Будує багаторядкове текстове представлення дерева файлової системи."""
    pad = "  " * indent
    match node:
        case File() as file_node:
            return f"{pad}- {file_node.label()}"
        case Link() as link_node:
            return f"{pad}@ {link_node.label()}"
        case Directory(children=children) as dir_node:
            header = f"{pad}+ {dir_node.label()}"
            if not children:
                return header
            rendered_children = [render_tree(child, indent + 1) for child in children]
            return "\n".join([header, *rendered_children])
    assert_never(node)
