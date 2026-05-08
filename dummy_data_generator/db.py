import json
from dataclasses import asdict
from pathlib import Path

from .models import Order, STATUSES


def _status_file(data_dir: Path, status: str) -> Path:
    return data_dir / f"{status.lower()}.json"


def reset_and_insert(orders: list[Order], data_dir: Path) -> None:
    data_dir.mkdir(parents=True, exist_ok=True)

    grouped: dict[str, dict] = {s: {} for s in STATUSES}
    for order in orders:
        grouped[order.status][order.order_no] = asdict(order)

    for status, records in grouped.items():
        _status_file(data_dir, status).write_text(
            json.dumps(records, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
