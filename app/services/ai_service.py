import os
import json
import re

from groq import Groq
from dotenv import load_dotenv

load_dotenv()

client = Groq(
    api_key=os.getenv("GROQ_API_KEY")
)

def extract_invoice_data(raw_text):

    prompt = f"""
    You are a highly accurate invoice extraction AI.

    Extract invoice information EXACTLY from the OCR text.

    Rules:
    1. Return ONLY valid JSON
    2. Do NOT add markdown
    3. Do NOT hallucinate values
    4. Keep values exactly as present
    5. If data missing return null
    6. Currency should be ISO format like INR/USD
    7. Extract exact item names carefully

    Expected JSON:

    {{
    "vendor_name": "",
    "invoice_number": "",
    "invoice_date": "",
    "total_amount": "",
    "tax_amount": "",
    "currency": "",
    "payment_method": "",
    "items": [
        {{
        "item_name": "",
        "item_quantity": "",
        "item_rate": "",
        "item_amount": ""
        }}
    ]
    }}

    OCR TEXT:
    {raw_text}
    """

    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[
            {
                "role": "user",
                "content": prompt
            }
        ],
        temperature=0
    )

    result = response.choices[0].message.content

    try:

        # Remove markdown code blocks if present
        result = re.sub(r"```json", "", result)
        result = re.sub(r"```", "", result)

        # Clean whitespace
        result = result.strip()

        parsed_json = json.loads(result)

        return parsed_json

    except Exception as e:

        return {
            "error": "Failed to parse AI response",
            "exception": str(e),
            "raw_response": result
        }