import re
import json

def parse_aps_180(text):
    # This parser uses a simpler, line-by-line approach for APS 180.

    # Find the Table of Contents and the start of the main content.
    toc_match = re.search(r'Table of Contents', text, re.IGNORECASE)
    if not toc_match:
        print("Could not find 'Table of Contents'.")
        return None

    toc_start_index = toc_match.start()

    authority_section_index = text.find("Authority\n", toc_start_index)
    if authority_section_index == -1:
        print("Could not find the 'Authority' section after the ToC.")
        return None

    toc_text = text[toc_start_index:authority_section_index]

    # Parse the ToC to get the list of titles.
    toc_pattern = re.compile(r'^(.*?)\s*\.{2,}\s*(\d+)$', re.MULTILINE)
    toc_entries = toc_pattern.findall(toc_text)
    titles = [entry[0].strip() for entry in toc_entries]

    if not titles:
        print("No titles found in the Table of Contents.")
        return None

    # --- Line-by-line parsing ---
    document_content = {title: [] for title in titles}
    current_title = None

    lines = text.split('\n')

    # We start searching for titles after the ToC.
    start_line = 0
    for i, line in enumerate(lines):
        if "Authority" in line:
            start_line = i
            break

    for i in range(start_line, len(lines)):
        line = lines[i].strip()

        # Check if the line is a title
        found_title = False
        for title in titles:
            # We need a flexible match for the title.
            # Let's check if the line contains the title, case-insensitively.
            if title.lower() in line.lower():
                current_title = title
                found_title = True
                break

        if not found_title and current_title:
            document_content[current_title].append(lines[i])

    # Join the lines of content for each title
    for title, content_lines in document_content.items():
        document_content[title] = "\n".join(content_lines).strip()

    return document_content

with open('regulatory_documents/aps_180.txt', 'r', encoding='utf-8') as f:
    content = f.read()

parsed_data = parse_aps_180(content)

if parsed_data:
    with open('regulatory_documents/aps_180.json', 'w', encoding='utf-8') as f:
        json.dump(parsed_data, f, indent=2, ensure_ascii=False)
    print("Parsed data for APS 180 saved to regulatory_documents/aps_180.json")

    if 'credit risk exposures (SA-CCR)' in parsed_data and parsed_data['credit risk exposures (SA-CCR)']:
        print("Successfully parsed the 'SA-CCR' section.")
    else:
        print("Error: Failed to parse the 'SA-CCR' section.")
else:
    print("Failed to parse APS 180.")