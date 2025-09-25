import re
import json
import sys

def parse_document(text):
    # Find the Table of Contents to get the list of titles
    toc_start_index = text.find("Table of Contents")
    # A common starting point for the main content is a section like "Authority"
    # We will search for the first numbered paragraph as a more generic marker.
    first_paragraph_match = re.search(r'\n\s*1\.\s+', text)

    if toc_start_index == -1 or not first_paragraph_match:
        print("Table of Contents or first paragraph not found. Document structure might be different.")
        return None

    body_start_index = first_paragraph_match.start()
    toc_text = text[toc_start_index:body_start_index]

    # Parse the Table of Contents to get the titles
    toc_pattern = re.compile(r'^(.*?)\s*\.{2,}\s*(\d+)$', re.MULTILINE)
    toc_entries = toc_pattern.findall(toc_text)
    titles = [entry[0].strip() for entry in toc_entries]

    # --- First Pass: Identify all section headings ---
    section_positions = []

    # Find the start of the document body to avoid matching titles in the ToC
    search_start_pos = body_start_index

    for title in titles:
        # We need a flexible way to find headings, as formatting can vary.
        # Let's try to find the title at the beginning of a line, possibly with some whitespace.
        # We will also handle titles that are split across lines.
        # This regex joins the words of the title with whitespace matchers.
        pattern_text = r'\s+'.join(re.escape(word) for word in title.split())
        pattern = re.compile(r'^\s*' + pattern_text, re.MULTILINE | re.IGNORECASE)

        match = pattern.search(text, pos=search_start_pos)
        if match:
            section_positions.append({'title': title, 'start': match.start(), 'end': match.end()})
            search_start_pos = match.end() # Continue searching from the end of the last match
        else:
            # If the above fails, try a more lenient search that doesn't require the heading to be at the start of a line.
            # This is for cases where headings are not perfectly aligned.
            pattern = re.compile(pattern_text, re.MULTILINE | re.IGNORECASE)
            match = pattern.search(text, pos=search_start_pos)
            if match:
                 section_positions.append({'title': title, 'start': match.start(), 'end': match.end()})
                 search_start_pos = match.end()
            else:
                print(f"Warning: Could not find section heading for '{title}'")

    # Sort sections by their start position to ensure correct order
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

if __name__ == "__main__":
    if len(sys.argv) != 3:
        print("Usage: python parse_doc.py <input_file> <output_file>")
        sys.exit(1)

    input_file = sys.argv[1]
    output_file = sys.argv[2]

    try:
        with open(input_file, 'r', encoding='utf-8') as f:
            content = f.read()
    except FileNotFoundError:
        print(f"Error: Input file '{input_file}' not found.")
        sys.exit(1)

    parsed_data = parse_document(content)

    if parsed_data:
        try:
            with open(output_file, 'w', encoding='utf-8') as f:
                json.dump(parsed_data, f, indent=2, ensure_ascii=False)
            print(f"Parsed data saved to {output_file}")
        except IOError:
            print(f"Error: Could not write to output file '{output_file}'.")
            sys.exit(1)
    else:
        print(f"Failed to parse document {input_file}.")
        sys.exit(1)