"""Comparable micro-measurements for mutable and immutable media updates."""

from timeit import timeit

from baseline import MutableMediaItem, mutable_add_genre, mutable_bump_version
from core import add_genre, create_example_media, create_new_version


def test_measure_mutable_and_immutable_updates() -> None:
    iterations = 2000

    def mutable_operation() -> None:
        item = MutableMediaItem(1, "Benchmark film")
        mutable_add_genre(item, "drama")
        mutable_bump_version(item, "Benchmark film v2")

    immutable_template = create_example_media()

    def immutable_operation() -> None:
        item = add_genre(immutable_template, "history")
        create_new_version(item, title="Benchmark film v2")

    mutable_seconds = timeit(mutable_operation, number=iterations)
    immutable_seconds = timeit(immutable_operation, number=iterations)

    print(f"Mutable baseline:   {mutable_seconds:.6f} s ({iterations} iterations)")
    print(f"Immutable model:    {immutable_seconds:.6f} s ({iterations} iterations)")

    assert mutable_seconds > 0
    assert immutable_seconds > 0
