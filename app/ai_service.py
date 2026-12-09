
import json
from google import genai
from dotenv import load_dotenv
from app.schemas import SupplierQuotation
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
                "quantity": 0,
                "unit_price": 0,
                "total_price": 0
            }}
        ],
        "subtotal": null,
        "delivery_charges": null,
        "vat_amount": null,
        "total_amount": null,
        "delivery_days": null,
        "payment_terms": null,
        "currency": null
    }}

    Rules:
    - Do not invent information.
    - Use null for missing information.
    - Extract all listed products.
    - Return numeric values for quantity and prices.
    - Do not include Markdown code fences.

    Quotation document:

    {pdf_text}
    """
    print(pdf_text)
    response_text = ask_gemini(prompt)

    try:
        quotation_data = json.loads(response_text)
    except json.JSONDecodeError as exc:
        raise ValueError("Gemini returned invalid JSON.") from exc

    try:
        quotation = SupplierQuotation(**quotation_data)
    except ValidationError as exc:
        raise ValueError(
            "Gemini returned data that does not match the quotation schema."
        ) from exc

    return quotation
