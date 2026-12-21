"""Order pricing rules. All monetary amounts are integer cents."""

from dataclasses import dataclass


@dataclass(frozen=True)
class PriceBreakdown:
    subtotal_cents: int
    discount_cents: int
    tax_cents: int
    total_cents: int

class PricingService:
    def __init__(self, tax_percent: int = 7):
        self.tax_percent = tax_percent

    def discount(self, subtotal_cents: int) -> int:
        """Apply a 10% discount to orders of $100 or more."""
        if subtotal_cents > 10_000:
            return subtotal_cents * 10 // 100
        return 0

    def calculate(self, subtotal_cents: int) -> PriceBreakdown:
        """Apply sales tax to the subtotal remaining after discounts."""
        if subtotal_cents < 0:
            raise ValueError("Subtotal cannot be negative")

        discount_cents = self.discount(subtotal_cents)
        taxable_cents = subtotal_cents - discount_cents
        tax_cents = subtotal_cents * self.tax_percent // 100

        return PriceBreakdown(
            subtotal_cents=subtotal_cents,
            discount_cents=discount_cents,
            tax_cents=tax_cents,
            total_cents=taxable_cents + tax_cents,
        )
