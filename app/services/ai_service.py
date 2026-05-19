import os
import json

import google.generativeai as genai

from dotenv import load_dotenv
from PIL import Image
import fitz

load_dotenv()

genai.configure(
    api_key=os.getenv("GEMINI_API_KEY")
)

model = genai.GenerativeModel(
    "models/gemini-2.5-flash"
)


def convert_pdf_to_images(pdf_path):

    doc = fitz.open(pdf_path)

    image_paths = []

    for page_number in range(len(doc)):

        page = doc.load_page(page_number)

        pix = page.get_pixmap()

        image_path = f"app/uploads/page_{page_number}.png"

        pix.save(image_path)

        image_paths.append(image_path)

    return image_paths


def extract_invoice_data(file_path):

    images = []

    # PDF
    if file_path.lower().endswith(".pdf"):

        image_paths = convert_pdf_to_images(
            file_path
        )

        for path in image_paths:

            images.append(
                Image.open(path)
            )

    # Image
    else:

        images.append(
            Image.open(file_path)
        )

    prompt = """
You are an expert invoice and receipt extraction AI.

Analyze ALL pages carefully.

IMPORTANT:
This document may be:
- a photographed physical receipt
- thermal paper receipt
- restaurant bill
- handheld mobile photo

Even if image quality is imperfect,
extract all invoice/receipt information carefully.

Restaurant bills and thermal receipts are also valid invoices.

Do NOT reject photographed receipts.

IMPORTANT RULES:

1. Some invoices span multiple pages
2. Extract ALL items from ALL pages
3. Detect FINAL TOTAL from ALL pages
4. Detect PAYMENT METHOD from ALL pages
5. Detect TOTAL TAX from ALL pages
6. Return ONLY valid JSON
7. Do NOT return markdown
8. Do NOT add explanations
9. Do NOT hallucinate values
10. If field missing return empty string
11. Currency must be ISO format like INR/USD
12. Extract ALL line items carefully
13. Do NOT skip discounted items
14. item_rate should represent ORIGINAL item price
15. item_amount should represent FINAL payable amount
16. If discounts are present, associate them with the item above
17. Carefully detect discount-adjusted prices
18. Thermal-paper restaurant bills are valid receipts
19. Extract GST/CGST/SGST taxes carefully
20. Detect totals even if alignment is imperfect
21. Detect invoice number and date even from blurry images

IMPORTANT EXAMPLE:

Original Price: 2099
Discount: -1100
Final Payable: 999

Then:

"item_rate": "2099.00"
"item_amount": "999.00"

Detect payment methods like:
- UPI
- CASH
- CARD
- NET BANKING

Return ONLY valid JSON.

Expected JSON:

{
  "vendor_name": "",
  "invoice_number": "",
  "invoice_date": "",
  "total_amount": "",
  "tax_amount": "",
  "currency": "",
  "payment_method": "",
  "items": [
    {
      "item_name": "",
      "item_quantity": "",
      "item_rate": "",
      "item_amount": ""
    }
  ]
}
"""

    response = model.generate_content(
        [prompt] + images
    )

    result = response.text.strip()

    result = result.replace("```json", "")
    result = result.replace("```", "")
    result = result.strip()

    parsed_json = json.loads(result)

    return parsed_json

    prompt = """
You are an expert invoice and receipt extraction AI.

Analyze the uploaded invoice/receipt carefully and extract ALL information accurately.

IMPORTANT RULES:

1. Return ONLY valid JSON
2. Do NOT return markdown
3. Do NOT add explanations
4. Do NOT hallucinate values
5. If value missing return empty string
6. Extract ALL items present in the invoice
7. Do NOT skip discounted items
8. Carefully identify FINAL payable total
9. Carefully identify TOTAL TAX
10. Carefully identify PAYMENT METHOD
11. Currency must be ISO format like INR/USD
12. Quantity should be numeric only
13. item_rate should be original item price
14. item_amount should be final payable item amount
15. Include discounted items correctly
16. Detect payment methods like:
   - UPI
   - CASH
   - CARD
   - NET BANKING

VERY IMPORTANT:

- "Total", "Grand Total", "Amount Paid", or "Final Amount"
  usually represents total_amount

- "Total Tax", "GST", "CGST+SGST", or "VAT"
  represents tax_amount

- Do NOT miss any line items

Expected JSON format:

{
  "vendor_name": "",
  "invoice_number": "",
  "invoice_date": "",
  "total_amount": "",
  "tax_amount": "",
  "currency": "",
  "payment_method": "",
  "items": [
    {
      "item_name": "",
      "item_quantity": "",
      "item_rate": "",
      "item_amount": ""
    }
  ]
}
"""

    response = model.generate_content(
        [prompt, image]
    )

    result = response.text.strip()

    # Remove markdown
    result = result.replace("```json", "")
    result = result.replace("```", "")
    result = result.strip()

    parsed_json = json.loads(result)

    return parsed_json