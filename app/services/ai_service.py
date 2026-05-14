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

    STRICT RULES:
    1. Return ONLY valid JSON
    2. Do NOT add explanations
    3. Do NOT add markdown
    4. Do NOT add notes
    5. Do NOT hallucinate values
    6. Keep values exactly as present
    7. If a field is missing return null
    8. Currency should be ISO format like INR/USD
    9. Extract exact item names carefully

    Expected JSON format:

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

    try:

        response = client.chat.completions.create(
            model="meta-llama/llama-4-scout-17b-16e-instruct",
            messages=[
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            temperature=0,
            max_tokens=1024
        )

        result = response.choices[0].message.content

        # Remove markdown if present
        result = re.sub(r"```json", "", result)
        result = re.sub(r"```", "", result)

        result = result.strip()

        # Extract only JSON object
        json_match = re.search(r'\{.*\}', result, re.DOTALL)

        if not json_match:
            raise ValueError("No valid JSON found in AI response")

        json_string = json_match.group()

        parsed_json = json.loads(json_string)

        return {
            "success": True,
            "data": parsed_json
        }

    except Exception as e:

        return {
            "success": False,
            "error": "Failed to parse AI response",
            "exception": str(e),
            "raw_response": result if 'result' in locals() else None
        }