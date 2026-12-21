"""Demonstration entry point for the sample bookstore application."""

from inventory import Inventory, Product
from orders import OrderLine, OrderService
from pricing import PricingService


def create_store() -> tuple[Inventory, OrderService]:
    inventory = Inventory(
        [
            Product("BK-101", "Python Programming", 5_000, 10),
            Product("BK-102", "Computer Networks", 6_000, 5),
            Product("BK-103", "Operating Systems", 7_500, 3),
        ]
    )
    return inventory, OrderService(inventory, PricingService())


def main() -> None:
    inventory, service = create_store()

    first_order = service.checkout(
        [
            OrderLine("BK-101", 1),
            OrderLine("BK-102", 1),
        ]
    )
    print(f"Order #{first_order.order_id}: {first_order.pricing}")

    print("\nAttempting a second order...")
    try:
        service.checkout(
            [
                OrderLine("BK-101", 2),
                OrderLine("BK-103", 4),
            ]
        )
    except ValueError as error:
        print(f"Checkout failed: {error}")

    print("\nRemaining stock:")
    for sku, product in inventory.products.items():
        print(f"{sku}: {product.stock}")

    service.cancel(first_order.order_id)
    print("\nFirst order canceled.")


if __name__ == "__main__":
    main()
