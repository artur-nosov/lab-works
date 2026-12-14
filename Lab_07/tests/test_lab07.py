"""Тести лабораторної роботи №7, варіант 8 (Музичний каталог)."""

from __future__ import annotations

import io
import json
from functools import partial
from operator import attrgetter, itemgetter, methodcaller
from pathlib import Path
from typing import Any

import pytest

from loaders import load_tracks
from models import TrackRank
from pipeline import (
    clean_and_rank,
    matches_genre,
    normalize_track,
    pipeline,
    total_plays,
)

SAMPLE: list[dict[str, Any]] = [
    {
        "title": " obiimy ",
        "artist": "okean elzy",
        "genre": "Rock",
        "duration": "227",
        "plays": "18500",
    },
    {
        "title": "alpha",
        "artist": "the hardkiss",
        "genre": "rock",
        "duration": "210",
        "plays": "18500",
    },
    {
        "title": "stefania",
        "artist": "kalush",
        "genre": "hip-hop",
        "duration": "179",
        "plays": "24000",
    },
]


def test_pipeline_uses_functions_in_order() -> None:
    assert pipeline(3, lambda x: x + 1, lambda x: x * 2, lambda x: x + 1) == 9


def test_partial_configured_genre_filter() -> None:
    is_rock = partial(matches_genre, genre="  ROCK ")
    assert is_rock(normalize_track(SAMPLE[0])) is True
    assert is_rock(normalize_track(SAMPLE[2])) is False


def test_load_json_string_and_list_copies() -> None:
    assert load_tracks(json.dumps(SAMPLE)) == SAMPLE
    loaded = load_tracks(SAMPLE)
    assert loaded == SAMPLE
    assert loaded[0] is not SAMPLE[0]


def test_load_json_and_csv_paths(tmp_path: Path) -> None:
    json_path = tmp_path / "tracks.json"
    json_path.write_text(json.dumps(SAMPLE), encoding="utf-8")
    assert load_tracks(json_path) == SAMPLE
    assert load_tracks(str(json_path)) == SAMPLE

    csv_path = tmp_path / "tracks.csv"
    csv_path.write_text(
        "title,artist,genre,duration,plays\nobiimy,okean elzy,rock,227,18500\n",
        encoding="utf-8",
    )
    assert load_tracks(csv_path)[0]["title"] == "obiimy"


def test_load_open_json_and_csv_streams() -> None:
    json_stream = io.StringIO(json.dumps(SAMPLE))
    assert load_tracks(json_stream) == SAMPLE

    csv_stream = io.StringIO(
        "title,artist,genre,duration,plays\nobiimy,okean elzy,rock,227,18500\n"
    )
    csv_stream.name = "tracks.csv"
    assert load_tracks(csv_stream)[0]["plays"] == "18500"


def test_unsupported_source_and_validation() -> None:
    with pytest.raises(TypeError):
        load_tracks(42)
    with pytest.raises(ValueError):
        load_tracks([1, 2])
    with pytest.raises(ValueError):
        normalize_track(
            {
                "title": "A",
                "artist": "B",
                "genre": "rock",
                "duration": -1,
                "plays": 10,
            }
        )


def test_clean_and_rank_filters_genre_and_sorts() -> None:
    ranked = clean_and_rank(SAMPLE, genre="rock", top=2)
    # Обидва треки мають plays=18500, отже 'Alpha' передує 'Obiimy'
    assert [row["title"] for row in ranked] == ["Alpha", "Obiimy"]
    assert total_plays(ranked) == 37000


def test_top_zero_and_negative() -> None:
    assert clean_and_rank(SAMPLE, top=0) == []
    with pytest.raises(ValueError):
        clean_and_rank(SAMPLE, top=-1)


def test_total_ordering_all_comparisons() -> None:
    best = TrackRank("Alpha", "The Hardkiss", "rock", 210.0, 18500)
    middle = TrackRank("Obiimy", "Okean Elzy", "rock", 227.0, 18500)
    low = TrackRank("Zhuravli", "The Hardkiss", "rock", 215.0, 12000)

    assert best > middle and best >= middle
    assert middle < best and middle <= best
    assert best != middle
    assert best == TrackRank(" alpha ", " the hardkiss ", "ROCK", 210.0, 18500)
    assert sorted([best, middle, low]) == [low, middle, best]


def test_total_ordering_other_type_returns_not_implemented() -> None:
    track = TrackRank("Alpha", "Artist", "rock", 200.0, 100)
    assert track.__eq__(object()) is NotImplemented
    assert track.__lt__(object()) is NotImplemented


def test_operator_helpers() -> None:
    rows = [{"title": " Alpha ", "plays": 100}, {"title": "Beta", "plays": 250}]
    assert sorted(rows, key=itemgetter("plays"), reverse=True)[0]["title"] == "Beta"
    assert methodcaller("title")(methodcaller("strip")("  alpha  ")) == "Alpha"
    objects = [
        TrackRank("Alpha", "A", "rock", 200.0, 100),
        TrackRank("Beta", "B", "rock", 200.0, 250),
    ]
    assert attrgetter("plays")(max(objects)) == 250
