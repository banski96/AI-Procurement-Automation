
from decimal import Decimal

from app.schemas import SupplierQuotation


def validate_quotation(quotation: SupplierQuotation) -> dict:
    errors = []
    warnings = []

    # Check individual item calculations
    for item in quotation.items:
        calculated_total = item.quantity * item.unit_price

        if calculated_total != item.total_price:
            errors.append(
                f"Line total mismatch for {item.product_name}: "
                f"expected {calculated_total}, "
                f"received {item.total_price}"
            )

    # Check item subtotal
    if quotation.subtotal is not None:
        calculated_subtotal = sum(
            (item.total_price for item in quotation.items),
            Decimal("0")
        )

        if calculated_subtotal != quotation.subtotal:
            errors.append(
                f"Subtotal mismatch: expected {calculated_subtotal}, "
                f"received {quotation.subtotal}"
            )
    else:
        warnings.append("Subtotal is missing")

    # Check final quotation amount
    if quotation.total_amount is not None:
        if (
            quotation.subtotal is not None
            and quotation.vat_amount is not None
        ):
            expected_total = (
                quotation.subtotal
                - (quotation.discount_amount or Decimal("0"))
                + (quotation.delivery_charges or Decimal("0"))
                + quotation.vat_amount
            )
            if expected_total != quotation.total_amount:
                errors.append(
                    f"Final amount mismatch: expected {expected_total}, "
                    f"received {quotation.total_amount}"
                )
    else:
        warnings.append("Total amount is missing")

    if quotation.vat_amount is None:
        warnings.append("VAT amount is missing")

    # Determine validation status
    if errors:
        status = "invalid"
    elif warnings:
        status = "incomplete"
    else:
        status = "valid"

    return {
        "status": status,
        "errors": errors,
        "warnings": warnings
    }
