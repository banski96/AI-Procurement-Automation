
from decimal import Decimal

import pytest

from app.schemas import QuotationItem, SupplierQuotation
from app.comparison import compare_quotations, prepare_analysis_data


@pytest.fixture
def supplier_quotations():
    """Create fresh supplier quotations for each test."""

    supplier_a = SupplierQuotation(
        supplier_name="Al Noor Office & IT Solutions LLC",
        currency="AED",
        items=[
            QuotationItem(
                product_name="27-Inch IPS Monitor",
                quantity=12,
                unit_price=Decimal("1250"),
                total_price=Decimal("15000"),
                category="product",
            ),
            QuotationItem(
                product_name="Dual-Arm Articulated Desk Mount",
                quantity=12,
                unit_price=Decimal("310"),
                total_price=Decimal("3720"),
                category="product",
            ),
            QuotationItem(
                product_name="Thunderbolt 4 Workstation Dock",
                quantity=8,
                unit_price=Decimal("790"),
                total_price=Decimal("6320"),
                category="product",
            ),
            QuotationItem(
                product_name="Braided USB-C 100W Cable",
                quantity=4,
                unit_price=Decimal("130"),
                total_price=Decimal("520"),
                category="product",
            ),
        ],
        subtotal=Decimal("25560"),
        delivery_charges=Decimal("440"),
        vat_amount=Decimal("1300"),
        total_amount=Decimal("27300"),
        delivery_days="5 days",
        payment_terms="30 days PDC or bank transfer",
    )

    supplier_b = SupplierQuotation(
        supplier_name="Gulf Tech Supplies LLC (Synthetic)",
        currency="AED",
        items=[
            QuotationItem(
                product_name="27-Inch IPS Monitor",
                quantity=12,
                unit_price=Decimal("1200"),
                total_price=Decimal("14400"),
                category="product",
            ),
            QuotationItem(
                product_name="Dual-Arm Articulated Desk Mount",
                quantity=12,
                unit_price=Decimal("300"),
                total_price=Decimal("3600"),
                category="product",
            ),
            QuotationItem(
                product_name="Thunderbolt 4 Workstation Dock",
                quantity=8,
                unit_price=Decimal("800"),
                total_price=Decimal("6400"),
                category="product",
            ),
            QuotationItem(
                product_name="Braided USB-C 100W Cable",
                quantity=4,
                unit_price=Decimal("100"),
                total_price=Decimal("400"),
                category="product",
            ),
        ],
        subtotal=Decimal("24800"),
        delivery_charges=Decimal("300"),
        vat_amount=Decimal("1255"),
        total_amount=Decimal("26355"),
        delivery_days="7 days",
        payment_terms="50% advance, 50% upon delivery",
    )

    return supplier_a, supplier_b


def test_compare_quotations(supplier_quotations):
    supplier_a, supplier_b = supplier_quotations

    result = compare_quotations([supplier_a, supplier_b])

    assert len(result) == 2
    assert result.iloc[0]["supplier"] == supplier_b.supplier_name
    assert result.iloc[0]["total_amount"] == Decimal("26355")
    assert result.iloc[0]["is_lowest"] == True

    assert result.iloc[1]["supplier"] == supplier_a.supplier_name
    assert result.iloc[1]["difference_from_lowest"] == Decimal("945")


def test_different_currencies(supplier_quotations):
    supplier_a, supplier_b = supplier_quotations
    supplier_b.currency = "USD"

    with pytest.raises(ValueError, match="different currencies"):
        compare_quotations([supplier_a, supplier_b])


def test_different_quantities(supplier_quotations):
    supplier_a, supplier_b = supplier_quotations

    supplier_b.items[0].quantity = 10
    supplier_b.items[0].total_price = Decimal("12000")

    # Keep the quotation's financial figures consistent.
    supplier_b.subtotal = Decimal("22400")
    supplier_b.total_amount = Decimal("23955")

    with pytest.raises(ValueError, match="different products or quantities"):
        compare_quotations([supplier_a, supplier_b])

def test_missing_total_amount(supplier_quotations):
    supplier_a, supplier_b = supplier_quotations
    supplier_b.total_amount = None

    with pytest.raises(ValueError, match="no total amount"):
        compare_quotations([supplier_a, supplier_b])


def test_product_name_normalization(supplier_quotations):
    supplier_a, supplier_b = supplier_quotations

    supplier_b.items[0].product_name = "  27-inch ips monitor  "

    result = compare_quotations([supplier_a, supplier_b])

    assert len(result) == 2

def test_invalid_quotation_is_rejected(supplier_quotations):
    supplier_a, supplier_b = supplier_quotations

    # Introduce an incorrect line total.
    supplier_b.items[0].total_price = Decimal("15000")

    with pytest.raises(ValueError, match="invalid quotation"):
        compare_quotations([supplier_a, supplier_b])


def test_incomplete_quotation_is_included(supplier_quotations):
    supplier_a, supplier_b = supplier_quotations

    # Simulate missing VAT information.
    supplier_b.vat_amount = None

    result = compare_quotations([supplier_a, supplier_b])

    assert len(result) == 2

    incomplete = result[
        result["supplier"] == supplier_b.supplier_name
    ].iloc[0]

    assert incomplete["validation_status"] == "incomplete"

def test_cheapest_incomplete_supplier_requires_review(supplier_quotations):
    supplier_a, supplier_b = supplier_quotations

    # Make supplier B incomplete.
    supplier_b.vat_amount = None

    result = compare_quotations([supplier_a, supplier_b])

    cheapest = result.iloc[0]

    assert cheapest["supplier"] == supplier_b.supplier_name
    assert cheapest["is_lowest"] == True
    assert cheapest["review_required"] == True
    assert cheapest["eligible_for_recommendation"] == False
    
def test_incomplete_quotation_has_warnings(supplier_quotations):
    supplier_a, supplier_b = supplier_quotations

    supplier_b.vat_amount = None

    result = compare_quotations([supplier_a, supplier_b])

    incomplete = result[
        result["supplier"] == supplier_b.supplier_name
    ].iloc[0]

    assert "VAT amount is missing" in incomplete["warnings"]


def test_duplicate_supplier_names(supplier_quotations):
    supplier_a, supplier_b = supplier_quotations

    # Give both quotations the same supplier name.
    supplier_b.supplier_name = supplier_a.supplier_name

    supplier_b.vat_amount = None

    result = compare_quotations([supplier_a, supplier_b])

    assert len(result) == 2
    assert list(result["validation_status"]) == [
        "incomplete",
        "valid"
    ]


def test_prepare_analysis_data(supplier_quotations):
    supplier_a, supplier_b = supplier_quotations

    comparison = compare_quotations([supplier_a, supplier_b])
    result = prepare_analysis_data(comparison)

    assert len(result["suppliers"]) == 2

    assert result["eligible_suppliers"] == [
        supplier_b.supplier_name,
        supplier_a.supplier_name,
    ]

    assert result["potential_savings"] == Decimal("945")


def test_prepare_analysis_data_ignores_ineligible_suppliers(
    supplier_quotations
):
    supplier_a, supplier_b = supplier_quotations

    # Make the cheapest supplier incomplete.
    supplier_b.vat_amount = None

    comparison = compare_quotations([supplier_a, supplier_b])
    result = prepare_analysis_data(comparison)

    assert result["eligible_suppliers"] == [
        supplier_a.supplier_name
    ]

    assert result["potential_savings"] == Decimal("0")


def test_prepare_analysis_data_without_eligible_suppliers(
    supplier_quotations
):
    supplier_a, supplier_b = supplier_quotations

    supplier_a.vat_amount = None
    supplier_b.vat_amount = None

    comparison = compare_quotations([supplier_a, supplier_b])
    result = prepare_analysis_data(comparison)

    assert result["eligible_suppliers"] == []
    assert result["potential_savings"] is None



def test_prepare_analysis_data_with_equal_prices(
    supplier_quotations
):
    supplier_a, supplier_b = supplier_quotations

    # Adjust Supplier B's VAT so its final amount matches Supplier A.
    supplier_b.vat_amount = Decimal("2200")
    supplier_b.total_amount = supplier_a.total_amount

    comparison = compare_quotations([supplier_a, supplier_b])
    result = prepare_analysis_data(comparison)

    assert result["potential_savings"] == Decimal("0")

def test_different_service_items_are_ignored(supplier_quotations):
    supplier_a, supplier_b = supplier_quotations

    supplier_a.items.append(
        QuotationItem(
            product_name="Standard Freight Delivery",
            category="service",
            quantity=1,
            unit_price=Decimal("450"),
            total_price=Decimal("450"),
        )
    )

    supplier_b.items.append(
        QuotationItem(
            product_name="Express Delivery and Installation",
            category="service",
            quantity=1,
            unit_price=Decimal("1200"),
            total_price=Decimal("1200"),
        )
    )

    # Adjust financial figures to keep both quotations valid.
    supplier_a.subtotal += Decimal("450")
    supplier_a.total_amount += Decimal("450")

    supplier_b.subtotal += Decimal("1200")
    supplier_b.total_amount += Decimal("1200")

    result = compare_quotations([supplier_a, supplier_b])

    assert len(result) == 2

def test_different_products_are_rejected(supplier_quotations):
    supplier_a, supplier_b = supplier_quotations

    supplier_b.items[0].product_name = "27-Inch Gaming Monitor"

    with pytest.raises(ValueError, match="different products or quantities"):
        compare_quotations([supplier_a, supplier_b])

def test_discounted_total_affects_supplier_ranking(supplier_quotations):
    supplier_a, supplier_b = supplier_quotations

    # Supplier A receives a discount of AED 2,000.
    supplier_a.discount_amount = Decimal("2000")
    supplier_a.total_amount = Decimal("25300")

    result = compare_quotations([supplier_a, supplier_b])

    # Supplier A should now be the cheapest.
    assert result.iloc[0]["supplier"] == supplier_a.supplier_name
    assert result.iloc[0]["total_amount"] == Decimal("25300")
    assert result.iloc[0]["is_lowest"] == True