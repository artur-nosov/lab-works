"""Console demo for Laboratory Work 3, Variant 8 (Media Catalog)."""

from __future__ import annotations

from core import (
    add_genre,
    add_rating,
    create_example_media,
    create_new_version,
    media_summary,
)
from model import Rating


def main() -> None:
    """Demonstrate pure updates on the immutable media catalog model."""
    item = create_example_media()
    print("=== MEDIA CATALOG (Lab 3, Variant 8) ===")
    print("Initial:", media_summary(item))
    print("Genres:", ", ".join(sorted(item.genres)))
    print("Metadata:", dict(item.metadata))

    with_rating = add_rating(item, Rating("Olena", 9, "Great cinematography"))
    with_genre = add_genre(with_rating, "folk")
    next_ver = create_new_version(
        with_genre,
        title="Shadows of Forgotten Ancestors (Restored)",
        metadata_updates={"restored": True},
    )

    print("\nAfter pure updates:")
    print("New version:", media_summary(next_ver))
    print("Genres:", ", ".join(sorted(next_ver.genres)))
    print("Metadata:", dict(next_ver.metadata))
    print("Original preserved:", media_summary(item))


if __name__ == "__main__":
    main()
