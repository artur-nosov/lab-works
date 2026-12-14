"""Immutability, deep freeze, hashability, and pure update tests (Lab 3, Variant 8)."""

from dataclasses import FrozenInstanceError
from types import MappingProxyType

import pytest

from core import (
    add_genre,
    add_rating,
    average_rating,
    create_example_media,
    create_new_version,
)
from model import MediaItem, Rating, freeze, make_metadata


def test_domain_entities_are_frozen() -> None:
    item = create_example_media()
    with pytest.raises(FrozenInstanceError):
        item.title = "Mutated"  # type: ignore[misc]

    rating = Rating("Ivan", 8, "Good")
    with pytest.raises(FrozenInstanceError):
        rating.score = 1  # type: ignore[misc]


def test_collections_use_immutable_types() -> None:
    item = create_example_media()
    assert isinstance(item.ratings, tuple)
    assert isinstance(item.genres, frozenset)
    assert isinstance(item.metadata, MappingProxyType)
    assert isinstance(item.metadata["awards"], tuple)


def test_deep_freeze_nested_structures() -> None:
    nested: dict[str, object] = {
        "tags": {"a", "b"},
        "nested_list": [1, {"k": "v"}, {2, 3}],
    }
    frozen = freeze(nested)
    assert isinstance(frozen, MappingProxyType)
    assert isinstance(frozen["tags"], frozenset)
    nested_list = frozen["nested_list"]
    assert isinstance(nested_list, tuple)
    assert isinstance(nested_list[1], MappingProxyType)
    assert isinstance(nested_list[2], frozenset)


def test_add_rating_returns_new_item_and_preserves_original() -> None:
    item = create_example_media()
    original_ratings = item.ratings
    original_meta = dict(item.metadata)
    updated = add_rating(item, Rating("Olena", 9, "Atmospheric"))

    assert updated is not item
    assert item.ratings is original_ratings
    assert dict(item.metadata) == original_meta
    assert len(item.ratings) == 1
    assert len(updated.ratings) == 2
    assert average_rating(updated) == pytest.approx(9.5)


def test_add_genre_returns_new_item_and_preserves_original() -> None:
    item = create_example_media()
    updated = add_genre(item, "Folk")

    assert updated is not item
    assert "folk" not in item.genres
    assert "folk" in updated.genres


def test_create_new_version_updates_version_and_metadata() -> None:
    item = create_example_media()
    v2 = create_new_version(
        item,
        title="Shadows (4K)",
        metadata_updates={"quality": "4K"},
    )

    assert v2 is not item
    assert item.version == 1
    assert v2.version == 2
    assert v2.title == "Shadows (4K)"
    assert v2.metadata["quality"] == "4K"
    assert "quality" not in item.metadata


def test_metadata_is_read_only_and_copied() -> None:
    awards = ["Golden Globe"]
    source: dict[str, object] = {"owner": "Artur", "awards": awards}
    metadata = make_metadata(source)

    source["owner"] = "Changed"
    awards.append("Mutated")

    assert metadata["owner"] == "Artur"
    assert metadata["awards"] == ("Golden Globe",)

    with pytest.raises(TypeError):
        metadata["owner"] = "Blocked"  # type: ignore[index]


def test_constructor_defensively_copies_collections() -> None:
    genres: set[str] = {"sci-fi"}
    ratings: list[Rating] = []
    metadata: dict[str, object] = {"studio": "Dovzhenko"}

    item = MediaItem(
        10,
        "Test Film",
        "movie",
        2022,
        1,
        ratings,  # type: ignore[arg-type]
        genres,  # type: ignore[arg-type]
        metadata,
    )

    genres.add("horror")
    ratings.append(Rating("Test", 7))
    metadata["studio"] = "Changed"

    assert item.genres == frozenset({"sci-fi"})
    assert item.ratings == ()
    assert item.metadata["studio"] == "Dovzhenko"


def test_validation_rejects_invalid_inputs() -> None:
    item = create_example_media()
    with pytest.raises(ValueError, match="already exists"):
        add_rating(item, Rating("Artur", 8))
    with pytest.raises(ValueError):
        Rating("Artur", 11)
    with pytest.raises(ValueError):
        add_genre(item, "   ")


def test_media_item_is_hashable() -> None:
    item = create_example_media()
    updated = add_genre(item, "history")

    catalog = {item, updated}
    assert len(catalog) == 2
    assert {item: "v1", updated: "v1+genre"}[item] == "v1"
