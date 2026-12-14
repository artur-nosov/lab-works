"""Консольна демонстрація дерева математичного виразу (Lab 4, Варіант 8)."""

from __future__ import annotations

import sys

from algorithms import (
    ExprEvaluator,
    build_shared_dag_expr,
    count_nodes,
    eval_iterative,
    eval_recursive,
    example_expr,
    tree_height,
)


def main() -> None:
    """Демонструє рекурсивне, мемоізоване та ітеративне обчислення виразу."""
    expr = example_expr()
    evaluator = ExprEvaluator()

    print("=== Дерево математичного виразу (Лабораторна робота 4, Варіант 8) ===")
    print(f"Ліміт рекурсії CPython: {sys.getrecursionlimit()}")
    print(f"Кількість вузлів: {count_nodes(expr)}")
    print(f"Висота дерева:    {tree_height(expr)}")
    print(f"eval_recursive:   {eval_recursive(expr)}")
    print(f"eval_memoized:    {evaluator.evaluate(expr)}")
    print(f"eval_iterative:   {eval_iterative(expr)}")
    print(f"Статистика кешу:  {evaluator.cache_info()}")

    dag = build_shared_dag_expr(14)
    evaluator.cache_clear()
    print("\nСпільні підвирази (глибина 14):")
    print(f"Значення DAG:     {evaluator.evaluate(dag)}")
    print(f"Кеш після DAG:    {evaluator.cache_info()}")


if __name__ == "__main__":
    main()
