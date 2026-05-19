ALLOWED_EXTENSIONS = [
    ".jpg",
    ".jpeg",
    ".png",
    ".pdf",
]

def validate_file(filename):

    filename = filename.lower()

    return any(
        filename.endswith(ext)
        for ext in ALLOWED_EXTENSIONS
    )