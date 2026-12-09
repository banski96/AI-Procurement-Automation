
from decimal import Decimal

import pytest

from app.schemas import QuotationItem, SupplierQuotation
from app.quotation_validator import validate_quotation


@pytest.fixture
def quotation():
    """Create a fresh valid supplier quotation for each test."""

    return SupplierQuotation(
        supplier_name="Al Noor Office & IT Solutions LLC",
        currency="AED",
        items=[
            QuotationItem(
                product_name="27-Inch IPS Monitor",
                quantity=12,
                unit_price=Decimal("1250"),
                total_price=Decimal("15000"),
            ),
            QuotationItem(
                product_name="Dual-Arm Desk Mount",
                quantity=12,
                unit_price=Decimal("310"),
                total_price=Decimal("3720"),
            ),
            QuotationItem(
                product_name="Thunderbolt 4 Dock",
                quantity=8,
                unit_price=Decimal("790"),
                total_price=Decimal("6320"),
            ),
            QuotationItem(
                product_name="USB-C Cable",
                quantity=4,
                unit_price=Decimal("130"),
                total_price=Decimal("520"),
            ),
        ],
        subtotal=Decimal("25560"),
        delivery_charges=Decimal("440"),
        vat_amount=Decimal("1300"),
        total_amount=Decimal("27300"),
        delivery_days=5,
        payment_terms="30 days PDC",
    )


def test_valid_quotation(quotation):
    errors = validate_quotation(quotation)

    assert errors == []


def test_incorrect_line_total(quotation):
    quotation.items[0].total_price = Decimal("15500")

    errors = validate_quotation(quotation)

    assert any("Line total mismatch" in error for error in errors)


def test_incorrect_subtotal(quotation):
    quotation.subtotal = Decimal("26000")

    errors = validate_quotation(quotation)

    assert any("Subtotal mismatch" in error for error in errors)


def test_incorrect_final_amount(quotation):
    quotation.total_amount = Decimal("28000")

    errors = validate_quotation(quotation)

    assert any("Final amount mismatch" in error for error in errors)
