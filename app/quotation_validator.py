
from decimal import Decimal

from app.schemas import SupplierQuotation


def validate_quotation(quotation: SupplierQuotation) -> list[str]:
    errors = []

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

    # Check final quotation amount
    if quotation.total_amount is not None:
        if quotation.subtotal is not None:
            expected_total = quotation.subtotal

            if quotation.delivery_charges is not None:
                expected_total += quotation.delivery_charges

            if quotation.vat_amount is not None:
                expected_total += quotation.vat_amount

            if expected_total != quotation.total_amount:
                errors.append(
                    f"Final amount mismatch: expected {expected_total}, "
                    f"received {quotation.total_amount}"
                )

    return errors
