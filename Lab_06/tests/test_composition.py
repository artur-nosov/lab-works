"""Тести композиції профілювання алгоритмів (Lab 6, Варіант 8)."""

from app import build_fib_profiles


def test_algorithm_profiling_compares_call_counts_deterministically() -> None:
    ticks = iter([0.0, 0.050, 1.0, 1.002, 2.0, 2.001])
    profiles = build_fib_profiles(clock=lambda: next(ticks))

    assert profiles["timed_naive"](8) == 21
    assert profiles["timed_memo"](8) == 21
    assert profiles["timed_iter"](8) == 21

    # Наївний робить значно більше викликів, ніж мемоізований та ітеративний
    naive_calls = profiles["fib_naive"].call_count()
    memo_calls = profiles["fib_memo_inner"].call_count()
    iter_calls = profiles["fib_iter"].call_count()

    assert naive_calls == 67
    assert memo_calls == 9
    assert iter_calls == 1
    assert any("fib_naive took 50.000 ms" in line for line in profiles["logs"])
    assert any("fib_memo took 2.000 ms" in line for line in profiles["logs"])
    assert any("fib_iter took 1.000 ms" in line for line in profiles["logs"])


def test_memoized_cache_hits_on_repeated_call() -> None:
    ticks = iter([0.0, 0.002, 1.0, 1.0001])
    profiles = build_fib_profiles(clock=lambda: next(ticks))

    assert profiles["timed_memo"](10) == 55
    first_calls = profiles["fib_memo_inner"].call_count()
    assert profiles["timed_memo"](10) == 55
    # Повторний виклик бере значення з кешу без нового виклику внутрішньої функції
    assert profiles["fib_memo_inner"].call_count() == first_calls
