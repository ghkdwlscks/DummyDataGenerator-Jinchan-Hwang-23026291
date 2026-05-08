import random
from datetime import date

from .models import Order, STATUSES

_CUSTOMER_NAMES = [
    "홍길동", "김철수", "이영희", "박민준", "최수연",
    "정다은", "강지훈", "윤서연", "임현우", "송미래",
    "한도현", "오지수",
]


def generate_orders(counts: dict[str, int], rng: random.Random) -> list[Order]:
    today = date.today().strftime("%Y%m%d")
    orders = []
    seq = 0
    for status in STATUSES:
        for _ in range(counts[status]):
            orders.append(Order(
                order_no=f"ORD-{today}-{seq:04d}",
                sample_id=f"S-{rng.randint(1, 50):03d}",
                customer_name=rng.choice(_CUSTOMER_NAMES),
                quantity=rng.randint(0, 100),
                status=status,
            ))
            seq += 1
    return orders
