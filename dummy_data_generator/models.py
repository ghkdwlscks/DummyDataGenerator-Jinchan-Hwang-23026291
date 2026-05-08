from dataclasses import dataclass

STATUSES = ["RESERVED", "REJECTED", "PRODUCING", "CONFIRMED", "RELEASED"]


@dataclass
class Order:
    order_no: str
    sample_id: str
    customer_name: str
    quantity: int
    status: str
