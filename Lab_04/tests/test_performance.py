"""Порівняння часу роботи без кешу, з мемоізацією та ітеративно (Lab 4, Варіант 8)."""

from timeit import timeit

from algorithms import (
    ExprEvaluator,
    build_shared_dag_expr,
    eval_iterative,
    eval_recursive,
)


def test_performance_comparison() -> None:
    dag = build_shared_dag_expr(18)

    recursive_time = timeit(lambda: eval_recursive(dag), number=3)
    memoized_time = timeit(lambda: ExprEvaluator().evaluate(dag), number=3)
    iterative_time = timeit(lambda: eval_iterative(dag), number=3)

    print(f"Recursive (no cache): {recursive_time:.6f} s")
    print(f"Memoized (lru_cache): {memoized_time:.6f} s")
    print(f"Iterative (stack):    {iterative_time:.6f} s")

    assert eval_recursive(dag) == eval_iterative(dag)
    assert ExprEvaluator().evaluate(dag) == eval_iterative(dag)
    assert recursive_time > 0
    assert memoized_time > 0
    assert iterative_time > 0
