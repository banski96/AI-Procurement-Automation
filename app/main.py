import logging
from app import logging_config
from fastapi import FastAPI, UploadFile, File, HTTPException
from app.pdf_processor import extract_text_from_pdf
from app.ai_service import extract_quotation_data, analyze_suppliers
from app.quotation_validator import validate_quotation
from app.comparison import compare_quotations, prepare_analysis_data

logger = logging.getLogger(__name__)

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

    logger.info("Received quotation upload: %s", file.filename)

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

        validation_result = validate_quotation(quotation)

        return {
            "filename": file.filename,
            "validation": validation_result,
            "quotation": quotation.model_dump(mode="json")
        }

    except HTTPException:
        raise

    except Exception as exc:
        logger.exception(
            "Failed to process quotation: %s",
            file.filename
        )
        raise HTTPException(
            status_code=500,
            detail=f"Failed to process quotation: {str(exc)}"
        )

@app.post("/compare")
async def compare_supplier_quotations(files: list[UploadFile] = File(...)):

    logger.info("Received %s quotation files for comparison", len(files))

    if len(files) < 2:
        raise HTTPException(
            status_code=400,
            detail="At least two PDF files are required for comparison."
        )

    quotations = []
    quotation_results = []

    for file in files:

        if not file.filename.lower().endswith(".pdf"):
            raise HTTPException(
                status_code=400,
                detail=f"{file.filename}: Only PDF files are supported."
            )

        try:
            file_bytes = await file.read()

            extracted_text = extract_text_from_pdf(file_bytes)

            if not extracted_text.strip():
                raise ValueError("No readable text found in PDF.")

            quotation = extract_quotation_data(extracted_text)

            validation_result = validate_quotation(quotation)

            if validation_result["status"] == "invalid":
                raise ValueError(
                    "; ".join(validation_result["errors"])
                )

            quotations.append(quotation)

            quotation_results.append({
                "filename": file.filename,
                "quotation": quotation.model_dump(mode="json")
            })

        except Exception as exc:
            raise HTTPException(
                status_code=400,
                detail=f"Failed to process {file.filename}: {str(exc)}"
            )

    try:
        comparison = compare_quotations(quotations)

        analysis_data = prepare_analysis_data(comparison)

        analysis = analyze_suppliers(analysis_data)

        return {
            "files_processed": len(quotation_results),
            "quotations": quotation_results,
            "comparison": comparison.to_dict(orient="records"),
            "analysis": analysis.model_dump(mode="json")
        }

    except ValueError as exc:
        raise HTTPException(
            status_code=400,
            detail=f"Comparison or AI analysis failed: {str(exc)}"
        )
