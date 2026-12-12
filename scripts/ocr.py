
import sys
from pathlib import Path
from pdf2image import convert_from_path
import pytesseract

# Get the PDF file path
pdf_path = Path(sys.argv[1])

# Get page range
start_page = int(sys.argv[2])
end_page = int(sys.argv[3])

# Create output folder
output_folder = Path("data/text")
output_folder.mkdir(parents=True, exist_ok=True)

# Convert PDF pages into images
images = convert_from_path(
    pdf_path,
    first_page=start_page,
    last_page=end_page
)

# Extract text from each page
extracted_text = ""

for page_number, image in enumerate(images, start=start_page):
    text = pytesseract.image_to_string(image, lang="eng")

    extracted_text += f"\n--- Page {page_number} ---\n"
    extracted_text += text

# Save extracted text
output_file = output_folder / f"{pdf_path.stem}.txt"

output_file.write_text(extracted_text, encoding="utf-8")

print("OCR completed successfully!")
print("Text saved at:", output_file)
