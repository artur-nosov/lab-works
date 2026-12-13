"""CLI and I/O shell for bank account turnover analysis (Variant 8)."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import List, Optional, Sequence, cast

from core import Record, TurnoverStats, build_pipeline, reduce_stats


def load_records(path: Path) -> List[Record]:
    """Load bank account records from a UTF-8 JSON file."""
    raw = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(raw, list):
        raise ValueError("Input JSON must contain a list of account records.")
    return cast(List[Record], raw)


def render_report(accounts: List[Record], stats: TurnoverStats) -> str:
    """Format processed Top-N accounts and aggregated turnover statistics."""
    header = "=== Bank Account Turnover Report (Top-N) ==="
    rows = [
        (
            f"  #{acc.get('id', 0)} {acc.get('name', '')} "
            f"[{acc.get('city', '')}] -> "
            f"turnover: {float(acc.get('turnover', 0.0)):.2f}"
        )
        for acc in accounts
    ]
    summary = [
        f"Count:        {stats['count']}",
        f"Turnover:     {stats['turnover']:.2f}",
        f"Avg turnover: {stats['avg_turnover']:.2f}",
    ]
    return "\n".join([header, *rows, *summary])


def parse_args(argv: Optional[Sequence[str]] = None) -> argparse.Namespace:
    """Parse command-line options for the bank account pipeline."""
    parser = argparse.ArgumentParser(
        description="Analyze bank account turnover using a functional pipeline."
    )
    parser.add_argument(
        "--data",
        type=Path,
        default=Path(__file__).with_name("sample_data.json"),
        help="Path to JSON file with account records.",
    )
    parser.add_argument(
        "--top",
        type=int,
        default=3,
        help="Number of top accounts to keep.",
    )
    parser.add_argument(
        "--boost-city",
        type=str,
        default="Lviv",
        help="City name eligible for the turnover boost factor.",
    )
    parser.add_argument(
        "--factor",
        type=float,
        default=1.1,
        help="Positive multiplier applied to the boosted city.",
    )
    parser.add_argument(
        "--min-turnover",
        type=float,
        default=1000.0,
        help="Minimum turnover threshold after city boost.",
    )
    return parser.parse_args(argv)


def main(argv: Optional[Sequence[str]] = None) -> int:
    """Load JSON input, run the pure pipeline, and print the formatted report."""
    args = parse_args(argv)
    records = load_records(args.data)
    pipeline = build_pipeline(
        top_n=args.top,
        city=args.boost_city,
        factor=args.factor,
        min_turnover=args.min_turnover,
    )
    top_accounts = pipeline(records)
    stats = reduce_stats(top_accounts)
    print(render_report(top_accounts, stats))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
