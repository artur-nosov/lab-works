"""Pure update and query operations for immutable media items (Variant 8)."""

from __future__ import annotations

from collections.abc import Iterable, Mapping
from dataclasses import replace

from model import MediaItem, Rating, make_metadata


def add_rating(item: MediaItem, rating: Rating) -> MediaItem:
    """Return a new MediaItem with an appended rating without mutating input."""
    if any(existing.user == rating.user for existing in item.ratings):
        raise ValueError(f"Rating from user '{rating.user}' already exists")
    return replace(item, ratings=item.ratings + (rating,))


def add_genre(item: MediaItem, genre: str) -> MediaItem:
    """Return a new MediaItem with an additional normalized genre."""
    normalized = genre.strip().lower()
    if not normalized:
        raise ValueError("Genre cannot be empty")
    return replace(item, genres=item.genres | frozenset({normalized}))


def create_new_version(
    item: MediaItem,
    *,
    title: str | None = None,
    metadata_updates: Mapping[str, object] | None = None,
) -> MediaItem:
    """Return a new versioned MediaItem with incremented version and updated fields."""
    next_title = title.strip() if title is not None else item.title
    if not next_title:
        raise ValueError("MediaItem title cannot be empty")
    merged_meta: dict[str, object] = dict(item.metadata)
    if metadata_updates is not None:
        merged_meta.update(metadata_updates)
    return replace(
        item,
        title=next_title,
        version=item.version + 1,
        metadata=make_metadata(merged_meta),
    )


def add_ratings(item: MediaItem, ratings: Iterable[Rating]) -> MediaItem:
    """Return a new MediaItem with multiple ratings added sequentially."""
    result = item
    for rating in ratings:
        result = add_rating(result, rating)
    return result


def average_rating(item: MediaItem) -> float:
    """Compute the arithmetic mean of ratings, or 0.0 when none exist."""
    if not item.ratings:
        return 0.0
    return sum(r.score for r in item.ratings) / len(item.ratings)


def media_summary(item: MediaItem) -> str:
    """Build a short human-readable summary of a MediaItem."""
    avg = average_rating(item)
    return (
        f"#{item.id} {item.title} ({item.year}, {item.media_type}, v{item.version}) | "
        f"avg={avg:.2f} | ratings={len(item.ratings)}"
    )


def create_example_media() -> MediaItem:
    """Create a deterministic MediaItem used by tests and the CLI demo."""
    return MediaItem(
        id=1,
        title="Shadows of Forgotten Ancestors",
        media_type="movie",
        year=1965,
        version=1,
        ratings=(Rating("Artur", 10, "Classic Ukrainian cinema"),),
        genres=frozenset({"drama", "classic"}),
        metadata={
            "director": "Sergei Parajanov",
            "country": "Ukraine",
            "awards": ["Mar del Plata"],
        },
    )
