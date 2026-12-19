
import sys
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
    "Create",
    "Knowledge"
]

valid_marks = [1, 2, 3, 4, 5, 6, 8, 10, 12, 15, 20]

marks_pattern = r"(?i)^\s*(?:\[(\d+)\]|\((\d+)\s*marks?\)|(\d+)\s*marks?)\s*$"
trailing_marks_pattern = r"\s+(\d{1,2})\s*$"

# Read cleaned text
pdf_path = Path(sys.argv[1])

file_path = Path("data/text") / f"{pdf_path.stem}.txt"
text = file_path.read_text(encoding="utf-8")

# Find main question headings and subquestion labels
matches = list(
    re.finditer(r"(?im)^[ \t]*Q\.?[ \t]*(\d+)\.?", text)
)

sub_matches = list(
    re.finditer(r"(?m)^[ \t]*([A-C])\)", text)
)


# Detect whether Q1 contains MCQs
q1_is_mcq = False

if matches and int(matches[0].group(1)) == 1:

    q1_start = matches[0].start()

    next_question = [
        q for q in matches
        if q.start() > q1_start
    ]

    q1_end = next_question[0].start() if next_question else len(text)

    q1_text = text[q1_start:q1_end].lower()

    mcq_keywords = [
        "mcq",
        "mcqs",
        "multiple choice question",
        "multiple choice questions",
        "objective type question",
        "objective type questions",
        "objective questions",
        "objective type",
        "compulsory objective question"
    ]

    if any(keyword in q1_text for keyword in mcq_keywords):
        q1_is_mcq = True


# Filter subquestions
valid_sub_matches = []

for sub in sub_matches:

    previous_questions = [
        q for q in matches if q.start() < sub.start()
    ]

    if not previous_questions:
        continue

    main_question = previous_questions[-1]
    question_number = int(main_question.group(1))

    # Exclude Q1 only when it contains MCQs
    if question_number == 1 and q1_is_mcq:
        continue

    valid_sub_matches.append((sub, main_question))


# Store individual questions
all_questions = []

for i, (sub, main_question) in enumerate(valid_sub_matches):

    # Find the starting position of question text
    start = sub.end()

    # Find the ending position
    end = len(text)

    if i + 1 < len(valid_sub_matches):
        end = valid_sub_matches[i + 1][0].start()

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

        # Ignore document footer and university headings
        if (
            re.search(
                r"\*\s*\*\s*\*\s*End\s*\*\s*\*\s*\*",
                line,
                re.IGNORECASE
            )
            or "DR. BABASAHEB AMBEDKAR TECHNOLOGICAL UNIVERSITY" in line.upper()
            or "REGULAR/SUPPLEMENTARY WINTER EXAMINATION" in line.upper()
        ):
            continue

        # Remove examination metadata appearing after question text
        line = re.split(
            r"\b(?:Course|Subject Code\s*&\s*Name|Max Marks|Date|Duration)\s*:",
            line,
            maxsplit=1,
            flags=re.IGNORECASE
        )[0].strip()

        if not line:
            continue

        # Detect learning levels at the end of a question line
        level_pattern = (
            r"\b(" + "|".join(learning_levels) + r")\s*,?\s*$"
        )

        level_match = re.search(
            level_pattern,
            line,
            re.IGNORECASE
        )

        if level_match:
            detected_level = level_match.group(1)

            if detected_level not in found_levels:
                found_levels.append(detected_level)

            line = line[:level_match.start()].rstrip(" ,")

        if not line:
            continue

        # Extract learning levels written on separate lines
        if line.lower() in [
            level.lower() for level in learning_levels
        ]:
            if line not in found_levels:
                found_levels.append(line)

        # Extract marks written as [6], (6 Marks), or 6 Marks
        elif re.match(marks_pattern, line):
            mark_match = re.match(marks_pattern, line)

            if marks is None:
                marks = next(
                    (int(value) for value in mark_match.groups() if value),
                    None
                )

        # Extract standalone marks such as 6 or 10
        elif line.isdigit() and int(line) in valid_marks:
            if marks is None:
                marks = int(line)

        # Ignore other standalone numbers such as page numbers
        elif line.isdigit():
            continue

        # Check for marks at the end of question text
        else:
            mark_match = re.search(trailing_marks_pattern, line)

            if (
                mark_match
                and int(mark_match.group(1)) in valid_marks
            ):
                if marks is None:
                    marks = int(mark_match.group(1))

                line = line[:mark_match.start()].strip()

            if line:
                cleaned_lines.append(line)

    # Create question dictionary
    question_data = {
        "question_number": f"Q{main_question.group(1)}",
        "sub_question": sub.group(1),
        "subject": "Cloud Computing",
        "content": " ".join(cleaned_lines),
        "learning_levels": found_levels,
        "marks": marks
    }

    all_questions.append(question_data)


# Save questions as JSON
output_file = (
    Path("data/text") / f"{pdf_path.stem}_questions.json"
)

with open(output_file, "w", encoding="utf-8") as file:
    json.dump(all_questions, file, indent=4)

print("Q1 contains MCQs:", q1_is_mcq)
print("Total questions extracted:", len(all_questions))
print("Questions saved at:", output_file)
