import easyocr
import fitz

# Initialize OCR reader
reader = easyocr.Reader(['en'])


def extract_text_from_image(image_path):

    # Read text from image
    results = reader.readtext(image_path)

    extracted_text = ""

    for result in results:

        text = result[1]

        extracted_text += text + "\n"

    return extracted_text


def extract_text_from_pdf(pdf_path):

    doc = fitz.open(pdf_path)

    full_text = ""

    for page in doc:

        text = page.get_text()

        full_text += text

    return full_text