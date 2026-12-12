import pymupdf
from pathlib import Path
from clean_text import clean_text

def extract_digital_text(pdf_path):

    document = pymupdf.open(pdf_path)

    all_text = ""

    for page in document:
        text = page.get_text()
        all_text += text

    document.close()

    return all_text

def extract_ocr_text(pdf_path):

    from pdf2image import convert_from_path
    import pytesseract

    images = convert_from_path(pdf_path)

    all_text = ""

    for page_number, image in enumerate(images, start=1):

        text = pytesseract.image_to_string(image, lang="eng")

        all_text += f"\n--- Page {page_number} ---\n"
        all_text += text

    return all_text

def process_pdf(pdf_path):

    extracted_text = extract_digital_text(pdf_path)

    if len(extracted_text.strip()) > 100:
        print("Using PyMuPDF extraction")
        return extracted_text

    else:
        print("Using OCR extraction")
        return extract_ocr_text(pdf_path)

# PDF location
pdf_path = "data/raw/question-paper.pdf"

# Extract text
extracted_text = process_pdf(pdf_path)
cleaned_text = clean_text(extracted_text)

# Check extracted text
if len(extracted_text.strip()) > 100:
    print("Text extracted successfully!")
else:
    print("Not enough text. OCR is required.")

# Save extracted text
output_folder = Path("data/text")
output_folder.mkdir(parents=True, exist_ok=True)

output_file = output_folder / "question-paper-pymupdf.txt"
output_file.write_text(cleaned_text, encoding="utf-8")

print("Text saved at:", output_file)
