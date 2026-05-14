import os

ALLOWED_EXTENSIONS = [".jpg", ".jpeg", ".png", ".pdf"]

def validate_file(filename):
    """
    Validate uploaded file type.
    """

    ext = os.path.splitext(filename)[1].lower()

    return ext in ALLOWED_EXTENSIONS