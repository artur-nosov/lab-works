"""Тести алгоритмів дерева математичного виразу (Lab 4, Варіант 8)."""

from dataclasses import FrozenInstanceError

import pytest

from algorithms import (
    Add,
    Expr,
    ExprEvaluator,
    Mul,
    Num,
    Sub,
    build_shared_dag_expr,
    count_nodes,
    eval_iterative,
    eval_memoized,
    eval_recursive,
    example_expr,
    tree_height,
)


@pytest.mark.parametrize(
    "expr, expected",
    [
        (Num(42), 42),
        (Add(Num(2), Num(3)), 5),
        (Sub(Num(10), Num(4)), 6),
        (Mul(Num(3), Num(7)), 21),
        (Mul(Add(Num(2), Num(3)), Sub(Num(7), Num(4))), 15),
        (example_expr(), 25),
    ],
)
def test_all_eval_implementations(expr: Expr, expected: int) -> None:
    assert eval_recursive(expr) == expected
    assert eval_memoized(expr) == expected
    assert eval_iterative(expr) == expected


def test_count_nodes_and_tree_height() -> None:
    leaf = Num(5)
    assert count_nodes(leaf) == 1
    assert tree_height(leaf) == 1

    expr = Mul(Add(Num(2), Num(3)), Num(4))
    assert count_nodes(expr) == 5
    assert tree_height(expr) == 3


def test_memoization_records_cache_hits_and_clears() -> None:
    evaluator = ExprEvaluator()
    dag = build_shared_dag_expr(10)

    result = evaluator.evaluate(dag)
    info = evaluator.cache_info()
    assert result == eval_iterative(dag)
    assert info.hits > 0
    assert info.misses > 0
    assert info.currsize > 0

    evaluator.cache_clear()
    cleared = evaluator.cache_info()
    assert cleared.currsize == 0
    assert cleared.hits == 0
    assert cleared.misses == 0


def test_deep_tree_beyond_recursion_limit_for_iterative_eval() -> None:
    # Глибина 1500 перевищує стандартний ліміт рекурсії CPython (1000)
    expr: Expr = Num(1)
    for _ in range(1500):
        expr = Add(expr, Num(1))

    assert eval_iterative(expr) == 1501


def test_input_expr_is_immutable() -> None:
    expr = Add(Num(2), Num(3))
    assert eval_recursive(expr) == eval_memoized(expr) == 5
    with pytest.raises(FrozenInstanceError):
        expr.left = Num(0)  # type: ignore[misc]


def test_invalid_dag_depth() -> None:
    with pytest.raises(ValueError):
        build_shared_dag_expr(0)
