"""Mutable baseline implementation used only for before/after measurements."""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class MutableMediaItem:
    """Mutable counterpart of MediaItem for microbenchmarking."""

    id: int
    title: str
    media_type: str = "movie"
    year: int = 2020
    version: int = 1
    ratings: list[dict[str, object]] = field(default_factory=list)
    genres: set[str] = field(default_factory=set)
    metadata: dict[str, object] = field(default_factory=dict)


def mutable_add_rating(
    item: MutableMediaItem, rating: dict[str, object]
) -> MutableMediaItem:
    item.ratings.append(rating)
    return item


def mutable_add_genre(item: MutableMediaItem, genre: str) -> MutableMediaItem:
    item.genres.add(genre)
    return item


def mutable_bump_version(item: MutableMediaItem, title: str) -> MutableMediaItem:
    item.title = title
    item.version += 1
    return item
