from fastapi import APIRouter, UploadFile, File
import os
import shutil

from app.services.ocr_service import (
    extract_text_from_image,
    extract_text_from_pdf
)

from app.services.ai_service import extract_invoice_data

from app.utils.file_handler import validate_file

router = APIRouter()

UPLOAD_DIR = "app/uploads"


@router.post("/extract-expense")
async def extract_expense(file: UploadFile = File(...)):

    # Validate file
    if not validate_file(file.filename):
        return {
            "success": False,
            "message": "Unsupported file type"
        }

    # Save uploaded file
    file_path = os.path.join(UPLOAD_DIR, file.filename)

    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    try:

        # Detect file type
        if file.filename.endswith(".pdf"):
            raw_text = extract_text_from_pdf(file_path)
        else:
            raw_text = extract_text_from_image(file_path)

        # Send OCR text to AI
        extracted_data = extract_invoice_data(raw_text)

        return {
            "success": True,
            "data": extracted_data
        }

    except Exception as e:

        return {
            "success": False,
            "message": str(e)
        }