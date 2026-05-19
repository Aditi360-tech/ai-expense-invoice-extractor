import fitz


INVOICE_KEYWORDS = [

    "invoice",
    "receipt",
    "bill",
    "gst",
    "total",
    "amount",
    "invoice no",
    "payment",
    "subtotal",
    "grand total"

]


def is_invoice_document(file_path):

    try:

        # Validate only PDFs cheaply
        if file_path.lower().endswith(".pdf"):

            doc = fitz.open(file_path)

            text = ""

            for page in doc:

                text += page.get_text()

            text = text.lower()

            match_count = 0

            for keyword in INVOICE_KEYWORDS:

                if keyword in text:

                    match_count += 1

            print("\nMATCH COUNT:", match_count)

            return match_count >= 2

        # Images go directly to Vision LLM
        return True

    except Exception as e:

        print("VALIDATION ERROR:", e)

        return False