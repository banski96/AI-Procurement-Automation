
from fastapi import FastAPI, UploadFile, File, HTTPException
from app.pdf_processor import extract_text_from_pdf
from app.ai_service import extract_quotation_data
from app.quotation_validator import validate_quotation

app = FastAPI(
    title="AI Procurement Automation",
    description="AI-powered supplier quotation comparison",
    version="1.0.0"
)


@app.get("/")
def home():
    return {
        "message": "AI Procurement Automation API is running"
    }

@app.post("/upload")
async def upload_quotation(file: UploadFile = File(...)):

    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(
            status_code=400,
            detail="Only PDF files are supported"
        )

    file_bytes = await file.read()

    try:
        extracted_text = extract_text_from_pdf(file_bytes)

        if not extracted_text.strip():
            raise HTTPException(
                status_code=400,
                detail="No readable text found in PDF"
            )

        quotation = extract_quotation_data(extracted_text)

        validation_errors = validate_quotation(quotation)

        return {
            "filename": file.filename,
            "validation": {
                "is_valid": len(validation_errors) == 0,
                "errors": validation_errors
            },
            "quotation": quotation.model_dump(mode="json")
        }

    except HTTPException:
        raise

    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to process quotation: {str(exc)}"
        )
