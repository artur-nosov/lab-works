"""Демонстрація лінивого аналізу логів (Lab 5, Варіант 8)."""

from __future__ import annotations

from streams import (
    drop,
    filter_log_levels,
    first_alert_windows,
    numbered_alerts,
    prefix_error_counts,
    take,
)


def sample_logs() -> list[str]:
    """Повертає демонстраційний потік рядків журналу."""
    return [
        "DEBUG Service booting",
        "INFO Listening on port 8080",
        "WARNING Slow DB response (240ms)",
        "INFO Request /api/orders 200",
        "ERROR Connection timeout to payment gateway",
        "WARNING Retry queue depth=12",
        "INFO Healthcheck OK",
        "ERROR Failed to persist transaction #408",
        "WARNING High memory usage 84%",
        "ERROR Disk quota almost reached",
    ]


def main() -> None:
    """Запускає лінивий конвеєр аналізу логів."""
    logs = sample_logs()
    print("=== Лабораторна робота 5 — варіант 8 (Лінивий аналіз логів) ===")

    alerts = take(4, filter_log_levels(logs))
    print("1. Перші 4 ERROR/WARNING:", alerts)

    windows = list(first_alert_windows(logs, limit=4, window_size=2))
    print("2. Ковзні вікна (k=2) по перших 4 збігах:")
    for window in windows:
        print("  ", window)

    print("3. Нумеровані записи після пропуску перших 2:")
    for idx, line in take(3, drop(2, numbered_alerts(logs))):
        print(f"   #{idx}: {line}")

    print("4. Префіксна кількість ERROR:", list(prefix_error_counts(logs)))


if __name__ == "__main__":
    main()
