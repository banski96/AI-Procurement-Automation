
import re
from decimal import Decimal

import pandas as pd

from app.schemas import SupplierQuotation
from app.quotation_validator import validate_quotation


def normalize_product_name(name: str) -> str:
    """Normalize product names for basic comparison."""
    return re.sub(r"\s+", " ", name.strip()).casefold()


def compare_quotations(
    quotations: list[SupplierQuotation],
) -> pd.DataFrame:
    """Compare supplier quotations with matching products and currency."""

    if len(quotations) < 2:
        raise ValueError("At least two quotations are required.")

    # Validate every quotation before comparing.
    for quotation in quotations:
        validation_errors = validate_quotation(quotation)

        if validation_errors:
            raise ValueError(
                f"{quotation.supplier_name} has an invalid quotation: "
                + "; ".join(validation_errors)
            )

    # Check that every quotation has a final amount and currency.
    for quotation in quotations:
        if quotation.total_amount is None:
            raise ValueError(
                f"{quotation.supplier_name} has no total amount."
            )

        if not quotation.currency:
            raise ValueError(
                f"{quotation.supplier_name} has no currency."
            )

    # Check that all quotations use the same currency.
    currencies = {
        quotation.currency.strip().upper()
        for quotation in quotations
    }

    if len(currencies) != 1:
        raise ValueError("Cannot compare quotations with different currencies.")

    # Build a product-and-quantity signature for each quotation.
    baskets = []

    for quotation in quotations:
        basket = sorted(
            (
                normalize_product_name(item.product_name),
                item.quantity,
            )
            for item in quotation.items
        )
        baskets.append(basket)

    # Check that all suppliers quoted the same basket.
    if any(basket != baskets[0] for basket in baskets[1:]):
        raise ValueError(
            "Cannot compare totals: suppliers quoted different products "
            "or quantities."
        )

    # Find the lowest quoted amount.
    lowest_total = min(
        quotation.total_amount for quotation in quotations
    )

    # Prepare comparison rows.
    comparison_data = []

    for quotation in quotations:
        comparison_data.append({
            "supplier": quotation.supplier_name,
            "currency": quotation.currency.upper(),
            "subtotal": quotation.subtotal,
            "delivery_charges": quotation.delivery_charges,
            "vat_amount": quotation.vat_amount,
            "total_amount": quotation.total_amount,
            "delivery_days": quotation.delivery_days,
            "payment_terms": quotation.payment_terms,
            "difference_from_lowest": (
                quotation.total_amount - lowest_total
            ),
            "is_lowest": quotation.total_amount == lowest_total,
        })

    # Organize the results into a Pandas DataFrame.
    return (
        pd.DataFrame(comparison_data)
        .sort_values("total_amount")
        .reset_index(drop=True)
    )
