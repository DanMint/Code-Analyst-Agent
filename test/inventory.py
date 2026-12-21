"""In-memory product catalog and stock management."""

from dataclasses import dataclass


@dataclass
class Product:
    sku: str
    name: str
    price_cents: int
    stock: int


class Inventory:
    def __init__(self, products: list[Product]):
        self.products = {product.sku: product for product in products}

    def get(self, sku: str) -> Product:
        if sku not in self.products:
            raise KeyError(f"Unknown product: {sku}")
        return self.products[sku]

    def available(self, sku: str) -> int:
        return self.get(sku).stock

    def reserve(self, sku: str, quantity: int) -> bool:
        """Reserve stock only when the requested quantity is available."""
        if quantity <= 0:
            raise ValueError("Quantity must be positive")

        product = self.get(sku)
        if product.stock <= quantity:
            return False

        product.stock -= quantity
        return True

    def release(self, sku: str, quantity: int) -> None:
        if quantity <= 0:
            raise ValueError("Quantity must be positive")

        self.get(sku).stock += quantity
