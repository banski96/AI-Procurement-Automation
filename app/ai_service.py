
import json
from google import genai
from dotenv import load_dotenv
from app.schemas import SupplierQuotation, SupplierAnalysis
from pydantic import ValidationError


load_dotenv()

client = genai.Client()

MODEL = "gemini-3.5-flash-lite"


def ask_gemini(prompt: str) -> str:

    response = client.interactions.create(
        model=MODEL,
        input=prompt
    )

    return response.output_text

def extract_quotation_data(pdf_text: str) -> SupplierQuotation:

    prompt = f"""
    You are an AI procurement assistant.

    Extract supplier quotation information from the document below.

    Return ONLY valid JSON using this structure:

    {{
        "supplier_name": "string",
        "items": [
            {{
                "product_name": "string",
                "category": "product or service",
                "quantity": 0,
                "unit_price": 0,
                "total_price": 0
            }}
        ],
        "subtotal": null,
        "discount_amount": null,
        "delivery_charges": null,
        "vat_amount": null,
        "total_amount": null,
        "delivery_days": "string or null",
        "payment_terms": null,
        "currency": null
    }}

    Rules:
    - Do not invent information.
    - Use null for missing information.
    - Extract all listed products.
    - Return numeric values for quantity and prices.
    - Do not include Markdown code fences.
    - Extract delivery_days as a string.
    - Preserve the complete delivery period as stated in the quotation.
    - Include the duration, time unit, and any relevant conditions.
    - Do not extract only the numeric portion of the delivery period.
    - Do not convert or reinterpret the stated delivery period.
    - Use null if no delivery period is provided.
    - Classify each quotation line item as either product or service.
    - Use product for physical goods and equipment.
    - Use service for delivery, installation, assembly, maintenance,
        and other non-physical services.
    - Do not omit service line items.
    - Preserve the original line item description.

    - Financial extraction rules:
    - Extract the subtotal exactly as stated in the quotation.
    - Extract delivery_charges only when a separate delivery
        charge or delivery fee is explicitly stated.
    - Do not classify a delivery-related line item as a
        separate delivery charge.
    - If delivery is included in the subtotal but no separate
        delivery amount is stated, use null.
    - Extract VAT separately from the subtotal.
    - Extract the final payable amount exactly as stated.
    - Never calculate missing financial values yourself.
    - Extract the total monetary discount as a positive number.
    - Use discount_amount for the monetary value of the discount.
    - Do not include the minus sign when extracting a discount.
    - If no discount is stated, use null.
    - Do not confuse a discount with delivery charges or a product line item.
    - Extract the discount exactly as stated.
    - Never calculate a discount amount from a percentage yourself.
    - Treat the subtotal as the amount before discount when a separate
        discount is stated.
    - Do not subtract the discount from the subtotal during extraction.

    Quotation document:

    {pdf_text}
    """
    response_text = ask_gemini(prompt)

    try:
        quotation_data = json.loads(response_text)
    except json.JSONDecodeError as exc:
        raise ValueError("Gemini returned invalid JSON.") from exc

    try:
        quotation = SupplierQuotation(**quotation_data)
    except ValidationError as exc:
        validation_errors = [
            {
                "field": ".".join(str(part) for part in error["loc"]),
                "message": error["msg"],
                "type": error["type"],
                "input": error.get("input")
            }
            for error in exc.errors()
        ]

        raise ValueError(
            "Gemini returned data that does not match the quotation schema: "
            + json.dumps(validation_errors, default=str)
        ) from exc

    return quotation


def analyze_suppliers(comparison_data: dict) -> SupplierAnalysis:
    """Generate an AI-assisted analysis of supplier quotations."""

    eligible_suppliers = comparison_data["eligible_suppliers"]

    # Do not ask Gemini to recommend a supplier if none are eligible.
    if not eligible_suppliers:
        return SupplierAnalysis(
            recommended_supplier=None,
            reasoning=(
                "No supplier is eligible for recommendation. "
                "All quotations require further review."
            ),
            cost_savings=None,
            considerations=[
                "Review the incomplete supplier quotations before making a decision."
            ],
        )

    prompt = f"""
    You are an AI procurement analysis assistant.

    Analyze the following supplier quotation comparison.

    Supplier comparison data:
    {json.dumps(comparison_data, default=str, indent=2)}

    Your task:
    - Recommend the best eligible supplier based only on the supplied data.
    - Consider total price, delivery schedule, and payment terms.
    - Explain why the supplier is recommended.
    - Identify meaningful trade-offs between suppliers.
    - Highlight missing information and warnings.
    - Never recommend a supplier that is not in the eligible_suppliers list.
    - Never invent product quality, supplier reputation, or other information.
    - If only one supplier is eligible, explain that there is no
        eligible alternative for comparison.

    Return ONLY valid JSON using this structure:

    {{
        "recommended_supplier": "supplier name",
        "reasoning": "explanation",
        "trade_offs": [],
        "considerations": []
    }}

    Do not include Markdown code fences.
    """

    response_text = ask_gemini(prompt)

    try:
        analysis_data = json.loads(response_text)
    except json.JSONDecodeError as exc:
        raise ValueError("Gemini returned invalid analysis JSON.") from exc

    # Calculate savings using Python, not Gemini.
    analysis_data["cost_savings"] = comparison_data["potential_savings"]

    try:
        analysis = SupplierAnalysis(**analysis_data)
    except ValidationError as exc:
        raise ValueError(
            "Gemini returned data that does not match the analysis schema: "
            + json.dumps(exc.errors(), default=str)
        ) from exc

    # Verify that Gemini selected an eligible supplier.
    if analysis.recommended_supplier not in eligible_suppliers:
        raise ValueError(
            "Gemini recommended a supplier that is not eligible."
        )

    return analysis
