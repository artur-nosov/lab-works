"""Точка входу для демонстрації лабораторної роботи №7, варіант 8."""

from __future__ import annotations

from operator import attrgetter
from pathlib import Path

from loaders import load_tracks
from models import TrackRank
from pipeline import clean_and_rank, total_plays

BASE = Path(__file__).parent


def main() -> None:
    """Демонструє конвеєр, singledispatch, operator та @total_ordering."""
    json_path = BASE / "sample_data.json"
    csv_path = BASE / "sample_data.csv"

    print("Лабораторна робота №7 — варіант 8 (Музичний каталог)")
    top_rock = clean_and_rank(json_path, genre="rock", top=3)
    print("Top-3 треки жанру 'rock':")
    for number, row in enumerate(top_rock, start=1):
        print(
            f"{number}. {row['title']} — {row['artist']} "
            f"(plays={row['plays']}, duration={row['duration']}s)"
        )
    print(f"Сумарні прослуховування Top-3: {total_plays(top_rock)}")

    print("\nЗавантаження CSV через singledispatch:")
    csv_rows = load_tracks(csv_path)
    print(f"Кількість записів у CSV: {len(csv_rows)}")

    print("\nПорівняння об'єктів TrackRank:")
    tracks = [
        TrackRank("  chameleon ", "okean elzy", "rock", 245.0, 12000),
        TrackRank("obiimy", "okean elzy", "rock", 227.0, 18500),
        TrackRank("alpha", "the hardkiss", "rock", 210.0, 18500),
    ]
    print(sorted(tracks, key=attrgetter("plays"), reverse=True))
    print(f"Найкращий трек: {max(tracks)}")


if __name__ == "__main__":
    main()
