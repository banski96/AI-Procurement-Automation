
from fastapi import FastAPI, UploadFile, File, HTTPException
from app.pdf_processor import extract_text_from_pdf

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

    extracted_text = extract_text_from_pdf(file_bytes)

    return {
        "filename": file.filename,
        "extracted_text": extracted_text
    }
