def clean_text(text):

    lines = text.splitlines()

    cleaned_lines = []

    for line in lines:
        if line.strip():
            cleaned_lines.append(line.strip())

    cleaned_text = "\n".join(cleaned_lines)

    return cleaned_text

