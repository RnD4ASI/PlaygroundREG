import os
import json
import re

def parse_regulation_file(filepath):
    """
    Parses a single regulation text file and returns a list of dictionaries,
    where each dictionary represents a paragraph.
    """
    with open(filepath, 'r') as f:
        lines = f.readlines()

    regulation_name = "Unknown"
    for i in range(min(10, len(lines))):
        match = re.search(r'(APS \d+)', lines[i])
        if match:
            regulation_name = match.group(1)
            break

    parsed_data = []
    current_attachment = "Main Body"
    current_paragraph_num = ""
    current_paragraph_text = ""
    in_paragraph = False

    for line in lines:
        attachment_match = re.match(r'Attachment ([A-Z]) – (.*)', line.strip())
        paragraph_match = re.match(r'\s*(\d+\.)\s*(.*)', line)

        if attachment_match:
            if in_paragraph:
                # Save the previous paragraph
                parsed_data.append({
                    "regulation": regulation_name,
                    "attachment": current_attachment,
                    "paragraph": current_paragraph_num,
                    "text": current_paragraph_text.strip()
                })
                current_paragraph_text = ""
                in_paragraph = False

            current_attachment = f"Attachment {attachment_match.group(1)} - {attachment_match.group(2).strip()}"

        elif paragraph_match:
            if in_paragraph:
                # Save the previous paragraph
                parsed_data.append({
                    "regulation": regulation_name,
                    "attachment": current_attachment,
                    "paragraph": current_paragraph_num,
                    "text": current_paragraph_text.strip()
                })

            in_paragraph = True
            current_paragraph_num = paragraph_match.group(1)
            current_paragraph_text = paragraph_match.group(2) + "\n"

        elif in_paragraph:
            current_paragraph_text += line

    # Save the last paragraph
    if in_paragraph:
        parsed_data.append({
            "regulation": regulation_name,
            "attachment": current_attachment,
            "paragraph": current_paragraph_num,
            "text": current_paragraph_text.strip()
        })

    return parsed_data

def main():
    """
    Parses all regulation text files in the 'regulations' directory and
    saves the output as JSON files.
    """
    regulations_dir = 'regulations'
    for filename in os.listdir(regulations_dir):
        if filename.endswith('.txt'):
            filepath = os.path.join(regulations_dir, filename)
            parsed_data = parse_regulation_file(filepath)

            json_filename = filename.replace('.txt', '.json')
            json_filepath = os.path.join(regulations_dir, json_filename)

            with open(json_filepath, 'w') as f:
                json.dump(parsed_data, f, indent=4)

            print(f"Successfully parsed {filename} and saved to {json_filename}")

if __name__ == '__main__':
    main()
