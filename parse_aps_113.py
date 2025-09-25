import re
import json

def parse_aps_113(text):
    # This parser is specifically tailored for the structure of APS 113.

    # Find the Table of Contents and the start of the main content.
    toc_start_index = text.find("Table of Contents")
    authority_section_index = text.find("Authority\n", toc_start_index)

    if toc_start_index == -1 or authority_section_index == -1:
        print("Could not find key markers for APS 113 structure.")
        return None

    toc_text = text[toc_start_index:authority_section_index]

    # Parse the ToC to get the list of titles
    toc_pattern = re.compile(r'^(.*?)\s*\.{2,}\s*(\d+)$', re.MULTILINE)
    toc_entries = toc_pattern.findall(toc_text)
    titles = [entry[0].strip() for entry in toc_entries]

    # --- First Pass: Identify all section headings ---
    section_positions = []
    search_offset = authority_section_index

    for title in titles:
        # The attachment headings in APS 113 are particularly tricky.
        # We need a very flexible regex to handle them.
        # This regex will match the words of the title in order, allowing for any whitespace (including newlines) between them.
        pattern_text = r'\s+'.join(re.escape(word) for word in title.split())

        # We will search for this pattern throughout the document body.
        # We will make it case-insensitive to be more robust.
        pattern = re.compile(pattern_text, re.IGNORECASE)

        match = pattern.search(text, pos=search_offset)
        if match:
            section_positions.append({'title': title, 'start': match.start(), 'end': match.end()})
            search_offset = match.end()
        else:
            print(f"Warning: Could not find section heading for '{title}'")

    # Sort sections by their start position
    section_positions.sort(key=lambda x: x['start'])

    # --- Second Pass: Extract content between headings ---
    document_content = {}
    for i, section in enumerate(section_positions):
        content_start = section['end']
        content_end = len(text) # Default for the last section
        if i + 1 < len(section_positions):
            content_end = section_positions[i+1]['start']

        document_content[section['title']] = text[content_start:content_end].strip()

    return document_content

with open('regulatory_documents/aps_113.txt', 'r', encoding='utf-8') as f:
    content = f.read()

parsed_data = parse_aps_113(content)

if parsed_data:
    with open('regulatory_documents/aps_113.json', 'w', encoding='utf-8') as f:
        json.dump(parsed_data, f, indent=2, ensure_ascii=False)
    print("Parsed data for APS 113 saved to regulatory_documents/aps_113.json")

    # Final check for all attachments
    all_found = True
    for title in parsed_data:
        if "Attachment" in title and (not parsed_data[title] or len(parsed_data[title]) < 10):
            print(f"Warning: Content for '{title}' seems short or empty.")
            all_found = False

    if all_found:
        print("Successfully parsed all sections of APS 113.")

else:
    print("Failed to parse APS 113.")