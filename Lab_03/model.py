"""Immutable domain models for the media catalog (Lab 3, Variant 8)."""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from types import MappingProxyType


def freeze(obj: object) -> object:
    """Recursively freeze nested mappings, sets, and sequences."""
    if isinstance(obj, Mapping):
        frozen_inner = {k: freeze(v) for k, v in obj.items()}
        return MappingProxyType(frozen_inner)
    if isinstance(obj, set):
        return frozenset(freeze(item) for item in obj)
    if isinstance(obj, (list, tuple)):
        return tuple(freeze(item) for item in obj)
    return obj


def make_metadata(
    source: Mapping[str, object] | None = None, **kwargs: object
) -> Mapping[str, object]:
    """Create a deeply frozen read-only metadata mapping from a private copy."""
    data: dict[str, object] = dict(source or {})
    data.update(kwargs)
    frozen = {k: freeze(v) for k, v in data.items()}
    return MappingProxyType(frozen)


@dataclass(frozen=True, slots=True)
class Rating:
    """An immutable user rating attached to a media item."""

    user: str
    score: int
    comment: str = ""

    def __post_init__(self) -> None:
        if not self.user.strip():
            raise ValueError("Rating user cannot be empty")
        if not 1 <= self.score <= 10:
            raise ValueError("Score must be between 1 and 10")


@dataclass(frozen=True, slots=True)
class MediaItem:
    """Immutable media catalog entry."""

    id: int
    title: str
    media_type: str
    year: int
    version: int
    ratings: tuple[Rating, ...]
    genres: frozenset[str]
    metadata: Mapping[str, object]

    def __post_init__(self) -> None:
        if self.id <= 0:
            raise ValueError("MediaItem id must be positive")
        if not self.title.strip():
            raise ValueError("MediaItem title cannot be empty")
        if self.media_type not in {"movie", "series", "album", "podcast"}:
            raise ValueError("Unsupported media_type")
        if self.year < 1888:
            raise ValueError("Release year is out of range")
        if self.version < 1:
            raise ValueError("Version must be at least 1")
        object.__setattr__(self, "ratings", tuple(self.ratings))
        object.__setattr__(self, "genres", frozenset(self.genres))
        object.__setattr__(self, "metadata", make_metadata(self.metadata))

    def __hash__(self) -> int:
        """Hash immutable domain fields; MappingProxyType metadata is excluded."""
        return hash(
            (
                self.id,
                self.title,
                self.media_type,
                self.year,
                self.version,
                self.ratings,
                self.genres,
            )
        )
