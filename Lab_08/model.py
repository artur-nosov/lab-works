"""ADT-модель файлової системи: File, Directory, Link (Lab 8, Варіант 8)."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Literal, Protocol, TypeAlias

Permission: TypeAlias = Literal["r", "rw", "rx", "rwx"]
LinkKind: TypeAlias = Literal["soft", "hard"]


class FileSystemError(ValueError):
    """Помилка некоректного вузла файлової системи."""


class Renderable(Protocol):
    """Структурний контракт для вузлів, що підтримують текстовий підпис."""

    @property
    def name(self) -> str: ...

    def label(self) -> str: ...


@dataclass(frozen=True)
class File:
    """Листовий вузол файлової системи — файл із розміром у байтах."""

    name: str
    size: int
    permission: Permission = "rw"

    def __post_init__(self) -> None:
        if not self.name.strip():
            raise FileSystemError("Ім'я файлу не може бути порожнім.")
        if self.size < 0:
            raise FileSystemError("Розмір файлу не може бути від'ємним.")

    def label(self) -> str:
        return f"{self.name} ({self.size} B, {self.permission})"


@dataclass(frozen=True)
class Link:
    """Символічне або жорстке посилання на цільовий шлях."""

    name: str
    target: str
    kind: LinkKind = "soft"

    def __post_init__(self) -> None:
        if not self.name.strip() or not self.target.strip():
            raise FileSystemError("Ім'я та ціль посилання не можуть бути порожніми.")

    def label(self) -> str:
        return f"{self.name} -> {self.target} [{self.kind}]"


@dataclass(frozen=True)
class Directory:
    """Рекурсивний вузол — каталог, що містить кортеж дочірніх вузлів."""

    name: str
    children: tuple[FSNode, ...] = ()
    permission: Permission = "rwx"

    def __post_init__(self) -> None:
        if not self.name.strip():
            raise FileSystemError("Ім'я каталогу не може бути порожнім.")
        object.__setattr__(self, "children", tuple(self.children))

    def label(self) -> str:
        return f"{self.name}/ ({self.permission})"


FSNode: TypeAlias = File | Directory | Link
