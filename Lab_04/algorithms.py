"""Рекурсивні, мемоізовані та ітеративні алгоритми (Lab 4, Варіант 8)."""

from __future__ import annotations

from dataclasses import dataclass
from functools import lru_cache
from typing import Protocol, TypeAlias


@dataclass(frozen=True, slots=True)
class Num:
    """Листовий вузол дерева виразу: ціле число (базовий випадок)."""

    value: int


@dataclass(frozen=True, slots=True)
class Add:
    """Бінарна операція додавання: left + right."""

    left: Expr
    right: Expr


@dataclass(frozen=True, slots=True)
class Sub:
    """Бінарна операція віднімання: left - right."""

    left: Expr
    right: Expr


@dataclass(frozen=True, slots=True)
class Mul:
    """Бінарна операція множення: left * right."""

    left: Expr
    right: Expr


Expr: TypeAlias = Num | Add | Sub | Mul


class CacheStatistics(Protocol):
    """Поля статистики, які повертає functools.lru_cache."""

    @property
    def hits(self) -> int: ...

    @property
    def misses(self) -> int: ...

    @property
    def maxsize(self) -> int | None: ...

    @property
    def currsize(self) -> int: ...


def eval_recursive(expr: Expr) -> int:
    """Чисте рекурсивне обчислення дерева виразу без кешування."""
    if isinstance(expr, Num):
        return expr.value
    if isinstance(expr, Add):
        return eval_recursive(expr.left) + eval_recursive(expr.right)
    if isinstance(expr, Sub):
        return eval_recursive(expr.left) - eval_recursive(expr.right)
    if isinstance(expr, Mul):
        return eval_recursive(expr.left) * eval_recursive(expr.right)
    raise TypeError(f"Непідтримуваний вузол виразу: {type(expr)!r}")


class ExprEvaluator:
    """Мемоізований обчислювач дерева виразу з @lru_cache для повторних підвиразів."""

    def __init__(self, maxsize: int | None = 1024) -> None:
        @lru_cache(maxsize=maxsize)
        def _solve(expr: Expr) -> int:
            if isinstance(expr, Num):
                return expr.value
            if isinstance(expr, Add):
                return _solve(expr.left) + _solve(expr.right)
            if isinstance(expr, Sub):
                return _solve(expr.left) - _solve(expr.right)
            if isinstance(expr, Mul):
                return _solve(expr.left) * _solve(expr.right)
            raise TypeError(f"Непідтримуваний вузол виразу: {type(expr)!r}")

        self._solve = _solve

    def evaluate(self, expr: Expr) -> int:
        """Обчислює значення виразу, кешуючи результати однакових підвиразів."""
        return self._solve(expr)

    def cache_info(self) -> CacheStatistics:
        """Повертає статистику кешу functools.lru_cache."""
        return self._solve.cache_info()

    def cache_clear(self) -> None:
        """Очищає кеш мемоізованих підвиразів."""
        self._solve.cache_clear()


@lru_cache(maxsize=1024)
def eval_memoized(expr: Expr) -> int:
    """Мемоізоване рекурсивне обчислення дерева виразу з @lru_cache."""
    if isinstance(expr, Num):
        return expr.value
    if isinstance(expr, Add):
        return eval_memoized(expr.left) + eval_memoized(expr.right)
    if isinstance(expr, Sub):
        return eval_memoized(expr.left) - eval_memoized(expr.right)
    if isinstance(expr, Mul):
        return eval_memoized(expr.left) * eval_memoized(expr.right)
    raise TypeError(f"Непідтримуваний вузол виразу: {type(expr)!r}")


def eval_iterative(expr: Expr) -> int:
    """Ітеративне post-order обчислення на явному стеку (без ліміту глибини CPython)."""
    stack: list[tuple[Expr, bool]] = [(expr, False)]
    values: list[int] = []

    while stack:
        node, visited = stack.pop()
        if isinstance(node, Num):
            values.append(node.value)
        elif not visited:
            stack.append((node, True))
            stack.append((node.right, False))
            stack.append((node.left, False))
        else:
            right_val = values.pop()
            left_val = values.pop()
            if isinstance(node, Add):
                values.append(left_val + right_val)
            elif isinstance(node, Sub):
                values.append(left_val - right_val)
            elif isinstance(node, Mul):
                values.append(left_val * right_val)
            else:
                raise TypeError(f"Непідтримуваний вузол виразу: {type(node)!r}")

    return values[0]


def count_nodes(expr: Expr) -> int:
    """Рекурсивно підраховує загальну кількість вузлів у дереві виразу."""
    if isinstance(expr, Num):
        return 1
    return 1 + count_nodes(expr.left) + count_nodes(expr.right)


def tree_height(expr: Expr) -> int:
    """Рекурсивно обчислює висоту дерева виразу (лист має висоту 1)."""
    if isinstance(expr, Num):
        return 1
    return 1 + max(tree_height(expr.left), tree_height(expr.right))


def build_shared_dag_expr(depth: int) -> Expr:
    """Будує дерево з повторними спільними підвиразами для демонстрації мемоізації."""
    if depth < 1:
        raise ValueError("Глибина має бути >= 1.")
    current: Expr = Num(1)
    for step in range(1, depth):
        if step % 2 == 1:
            current = Add(current, current)
        else:
            current = Sub(Mul(current, Num(2)), current)
    return current


def example_expr() -> Expr:
    """Повертає демонстраційне дерево виразу: ((2 + 3) * (7 - 4)) + ((2 + 3) * 2)."""
    shared = Add(Num(2), Num(3))
    return Add(Mul(shared, Sub(Num(7), Num(4))), Mul(shared, Num(2)))
