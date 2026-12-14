"""Предметна модель музичного треку для порівняння (Lab 7, Варіант 8)."""

from __future__ import annotations

from functools import total_ordering


@total_ordering
class TrackRank:
    """Ранг музичного треку: більше plays, а при рівності — менший title."""

    def __init__(
        self,
        title: str,
        artist: str,
        genre: str,
        duration: float,
        plays: int,
    ) -> None:
        self.title = title.strip().title()
        self.artist = artist.strip().title()
        self.genre = genre.strip().lower()
        self.duration = float(duration)
        self.plays = int(plays)

    def _key(self) -> tuple[int, str, str]:
        return (self.plays, self.title.casefold(), self.artist.casefold())

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, TrackRank):
            return NotImplemented
        return self._key() == other._key()

    def __lt__(self, other: object) -> bool:
        if not isinstance(other, TrackRank):
            return NotImplemented
        if self.plays != other.plays:
            return self.plays < other.plays
        # При однакових plays вищим вважається трек із меншим title за алфавітом
        return self.title.casefold() > other.title.casefold()

    def __repr__(self) -> str:
        return (
            f"TrackRank(title={self.title!r}, artist={self.artist!r}, "
            f"genre={self.genre!r}, duration={self.duration}, plays={self.plays})"
        )
