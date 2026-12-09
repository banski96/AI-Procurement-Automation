
from decimal import Decimal
from pydantic import BaseModel, Field


class QuotationItem(BaseModel):
    product_name: str
    quantity: int
    unit_price: Decimal
    total_price: Decimal


class SupplierQuotation(BaseModel):
    supplier_name: str
    items: list[QuotationItem]

    # Quotation financial details
    subtotal: Decimal | None = Field(default=None, ge=0)
    delivery_charges: Decimal | None = Field(default=None, ge=0)
    vat_amount: Decimal | None = Field(default=None, ge=0)
    total_amount: Decimal | None = Field(default=None, ge=0)

    # Commercial terms
    delivery_days: int | None = None
    payment_terms: str | None = None
    currency: str | None = None
