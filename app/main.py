
from fastapi import FastAPI, UploadFile, File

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

    return {
        "filename": file.filename,
        "content_type": file.content_type,
        "message": "Quotation received successfully"
    }
