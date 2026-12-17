
from decimal import Decimal
from pydantic import BaseModel, Field
from typing import Literal


class QuotationItem(BaseModel):
    product_name: str = Field(min_length=1)
    category: Literal["product", "service"]
    quantity: int = Field(gt=0)
    unit_price: Decimal = Field(ge=0)
    total_price: Decimal = Field(ge=0)
    

class SupplierQuotation(BaseModel):
    supplier_name: str = Field(min_length=1)
    items: list[QuotationItem] = Field(min_length=1)

    # Quotation financial details
    subtotal: Decimal | None = Field(default=None, ge=0)
    delivery_charges: Decimal | None = Field(default=None, ge=0)
    vat_amount: Decimal | None = Field(default=None, ge=0)
    total_amount: Decimal | None = Field(default=None, ge=0)
    discount_amount: Decimal | None = Field(default=None, ge=0)

    # Commercial terms
    delivery_days: str | None = None
    payment_terms: str | None = None
    currency: str | None = None

class SupplierAnalysis(BaseModel):
    recommended_supplier: str | None = None
    reasoning: str
    cost_savings: Decimal | None = None
    trade_offs: list[str] = Field(default_factory=list)
    considerations: list[str] = Field(default_factory=list)