
import fitz
from pathlib import Path


def extract_text(pdf_path):

    document = fitz.open(pdf_path)

    extracted_pages = []

    for page_number, page in enumerate(document):

        text = page.get_text("text")

        if text.strip():

            extracted_pages.append({
                "page": page_number + 1,
                "text": text
            })

    document.close()

    return extracted_pages
