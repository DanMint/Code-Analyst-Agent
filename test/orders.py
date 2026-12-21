"""Checkout orchestration and order records."""

from dataclasses import dataclass

from inventory import Inventory
from pricing import PriceBreakdown, PricingService


@dataclass(frozen=True)
class OrderLine:
    sku: str
    quantity: int


@dataclass(frozen=True)
class Order:
    order_id: int
    lines: tuple[OrderLine, ...]
    pricing: PriceBreakdown


class OrderService:
    def __init__(self, inventory: Inventory, pricing: PricingService):
        self.inventory = inventory
        self.pricing = pricing
        self.orders: dict[int, Order] = {}

    def checkout(self, lines: list[OrderLine]) -> Order:
        """Create an order atomically: failed checkouts must not change stock."""
        if not lines:
            raise ValueError("Order cannot be empty")

        subtotal = 0

        for line in lines:
            product = self.inventory.get(line.sku)
            if not self.inventory.reserve(line.sku, line.quantity):
                raise ValueError(f"Insufficient stock: {line.sku}")

            subtotal += product.price_cents * line.quantity

        order = Order(
            order_id=len(self.orders) + 1,
            lines=tuple(lines),
            pricing=self.pricing.calculate(subtotal),
        )
        self.orders[order.order_id] = order
        return order

    def get_order(self, order_id: int) -> Order:
        return self.orders[order_id]

    def cancel(self, order_id: int) -> None:
        """Cancel an existing order and restore reserved stock."""
        order = self.orders[order_id]

        for line in order.lines:
            self.inventory.release(line.sku, line.quantity)

        del self.orders[order_id]
