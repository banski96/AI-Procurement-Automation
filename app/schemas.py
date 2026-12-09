
from pydantic import BaseModel


class QuotationItem(BaseModel):
    product_name: str
    quantity: int
    unit_price: float
    total_price: float


class SupplierQuotation(BaseModel):
    supplier_name: str
    items: list[QuotationItem]
    delivery_days: int | None = None
    payment_terms: str | None = None
    currency: str | None = None
