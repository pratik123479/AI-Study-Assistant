from pathlib import Path
import re
import json

# Read cleaned text
file_path = Path("data/text/question-paper-pymupdf.txt")
text = file_path.read_text(encoding="utf-8")

# Find question headings
matches = list(re.finditer(r"Q\.\s*\d+", text))

# Create chunks
chunks = []

for i in range(len(matches)):

    start = matches[i].start()

    if i + 1 < len(matches):
        end = matches[i + 1].start()
    else:
        end = len(text)

    chunk = text[start:end]
    chunks.append(chunk)

# Convert chunks into dictionaries
all_questions = []

for i, chunk in enumerate(chunks):

    question_data = {
        "question_number": matches[i].group(),
        "subject": "Cloud Computing",
        "content": chunk
    }

    all_questions.append(question_data)

# Save questions as JSON
output_file = Path("data/text/question_chunks.json")

with open(output_file, "w", encoding="utf-8") as file:
    json.dump(all_questions, file, indent=4)