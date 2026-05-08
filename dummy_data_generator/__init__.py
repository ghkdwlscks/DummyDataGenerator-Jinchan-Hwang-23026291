import random
from pathlib import Path

from .generator import generate_orders
from .models import Order, STATUSES
from . import db

DATA_DIR = Path("data")


def generate(
    counts: dict[str, int],
    seed: int | None = None,
) -> list[Order]:
    _validate(counts)
    orders = generate_orders(counts, random.Random(seed))
    db.reset_and_insert(orders, DATA_DIR)
    return orders


def _validate(counts: dict[str, int]) -> None:
    missing = set(STATUSES) - counts.keys()
    extra = counts.keys() - set(STATUSES)
    if missing or extra:
        raise ValueError(
            f"counts 키는 정확히 {STATUSES} 이어야 합니다. "
            f"누락: {missing}, 미정의: {extra}"
        )
    for status, count in counts.items():
        if isinstance(count, bool) or not isinstance(count, int) or count < 0:
            raise ValueError(
                f"counts[{status!r}] 는 0 이상의 정수여야 합니다. (받은 값: {count!r})"
            )
