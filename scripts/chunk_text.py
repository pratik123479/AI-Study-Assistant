
from pathlib import Path
import re
import json

learning_levels = [
    "Remember",
    "Understand",
    "Apply",
    "Analyze",
    "Analyse",
    "Evaluate",
    "Create"
]

valid_marks = [1, 2, 3, 4, 5, 6, 8, 10, 12, 15, 20]

marks_pattern = r"(?i)^\s*(?:\[(\d+)\]|\((\d+)\s*marks?\)|(\d+)\s*marks?)\s*$"

# Read cleaned text
file_path = Path("data/text/question-paper-pymupdf.txt")
text = file_path.read_text(encoding="utf-8")

# Find main question headings and subquestion labels
matches = list(re.finditer(r"Q\.\s*\d+", text))
sub_matches = list(re.finditer(r"(?m)^[A-C]\)", text))

# Store individual questions
all_questions = []

for i, sub in enumerate(sub_matches):

    # Find the previous main question heading
    previous_questions = [
        q for q in matches if q.start() < sub.start()
    ]

    main_question = previous_questions[-1]

    # Find the starting position of question text
    start = sub.end()

    # Find the ending position
    end = len(text)

    if i + 1 < len(sub_matches):
        end = sub_matches[i + 1].start()

    # Check whether another main question appears first
    next_main = [
        q for q in matches if q.start() > sub.start()
    ]

    if next_main:
        end = min(end, next_main[0].start())

    # Extract question text
    question_text = text[start:end]

    lines = question_text.splitlines()

    cleaned_lines = []
    found_levels = []
    marks = None

    for line in lines:
        line = line.strip()

        if not line:
            continue

        # Extract learning levels
        if line.lower() in [level.lower() for level in learning_levels]:
            found_levels.append(line)

        # Extract marks written as [6], (6 Marks), or 6 Marks
        elif re.match(marks_pattern, line):
            mark_match = re.match(marks_pattern, line)

            marks = next(
                (value for value in mark_match.groups() if value),
                None
            )

        # Extract standalone marks such as 6 or 10
        elif line.isdigit() and int(line) in valid_marks:
            marks = int(line)

        # Ignore document footer and numeric watermarks
        elif "*** End ***" in line or line.isdigit():
            continue

        # Keep actual question content
        else:
            cleaned_lines.append(line)

    # Create question dictionary
    question_data = {
        "question_number": main_question.group(),
        "sub_question": sub.group()[0],
        "subject": "Cloud Computing",
        "content": " ".join(cleaned_lines),
        "learning_levels": found_levels,
        "marks": int(marks) if marks else None
    }

    all_questions.append(question_data)

# Save questions as JSON
output_file = Path("data/text/question_chunks.json")

with open(output_file, "w", encoding="utf-8") as file:
    json.dump(all_questions, file, indent=4)

print("Total questions extracted:", len(all_questions))
print("Questions saved at:", output_file)
