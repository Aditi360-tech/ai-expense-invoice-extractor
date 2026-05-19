from fastapi import APIRouter, UploadFile, File
import os
import shutil

from app.utils.file_handler import validate_file
from app.utils.invoice_validator import is_invoice_document

from app.services.ai_service import extract_invoice_data

router = APIRouter()

UPLOAD_DIR = "app/uploads"


@router.post("/extract-expense")
async def extract_expense(
    file: UploadFile = File(...)
):

    # Validate extension
    if not validate_file(file.filename):

        return {
            "success": False,
            "message": "Unsupported file type"
        }

    # Save uploaded file
    file_path = os.path.join(
        UPLOAD_DIR,
        file.filename
    )

    with open(file_path, "wb") as buffer:

        shutil.copyfileobj(
            file.file,
            buffer
        )

    # LOCAL validation BEFORE Gemini call
    is_invoice = is_invoice_document(
        file_path
    )

    if not is_invoice:

        return {
            "success": False,
            "message": "Uploaded document is not an invoice, receipt, or bill"
        }

    try:

        extracted_data = extract_invoice_data(
            file_path
        )

        return {
            "success": True,
            "data": extracted_data
        }

    except Exception as e:

        return {
            "success": False,
            "message": str(e)
        }