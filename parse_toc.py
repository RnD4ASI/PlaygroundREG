import re
import json

def parse_document(text):
    # Find the Table of Contents to get the list of titles
    toc_start_index = text.find("Table of Contents")
    authority_section_index = text.find("Authority\n", toc_start_index)

    if toc_start_index == -1 or authority_section_index == -1:
        print("Table of Contents not found or document structure is not as expected.")
        return None

    toc_text = text[toc_start_index:authority_section_index]

    # Parse the Table of Contents to get the titles
    toc_pattern = re.compile(r'^(.*?)\s*\.{2,}\s*(\d+)$', re.MULTILINE)
    toc_entries = toc_pattern.findall(toc_text)
    titles = [entry[0].strip() for entry in toc_entries]

    # --- First Pass: Identify all section headings ---
    # We'll build a regex that matches any of the titles.
    # This is more efficient than iterating and searching for each title separately.
    # We need to handle multi-line headings. The most reliable way is to normalize the text.
    # We'll replace newlines with spaces to handle multi-line titles, and then search in this normalized text.

    # Create a "search-friendly" version of the text and titles
    normalized_text = re.sub(r'\n', ' ', text)

    section_positions = []
    for title in titles:
        # Also normalize the title for searching
        normalized_title = re.sub(r'\s+', ' ', title)

        # Find all occurrences of the title in the normalized text.
        # We search from the end of the ToC.
        search_start = text.find("Authority\n", toc_start_index)

        try:
            # We need to find the match in the original text to get the correct index.
            # This is tricky with normalization. Let's try a different approach.
            # Let's stick to searching in the original text with a flexible regex.

            # The issue is that titles in the ToC might not exactly match the headings in the body.
            # Let's try a simpler approach: find the headings by their structure.
            # Headings are typically on their own line.

            # Resetting to a simpler, more direct regex strategy
            # This regex will match the title, allowing for newlines within it.
            pattern = re.compile(r'\s+'.join(re.escape(word) for word in title.split()), re.IGNORECASE)

            # We need to find the heading in the body, not the ToC.
            body_start_index = text.find("Authority\n", toc_start_index)

            match = pattern.search(text, pos=body_start_index)
            if match:
                section_positions.append({'title': title, 'start': match.start()})
            else:
                # Let's try to find headings that might be split weirdly.
                # Heuristic: if a line ends and the next starts with lowercase, it might be a split heading.
                # This is getting too complex. Let's assume the titles are mostly intact.
                # The issue might be with special characters.

                # A robust way is to find the start of each section by its title, which we have.
                # Let's manually fix the known problematic title for "Attachment B"
                if "Attachment B" in title:
                    # The actual heading is split on two lines.
                    search_title = "Attachment B – Risk weights for non-property\nexposures"
                    match_pos = text.find(search_title, body_start_index)
                    if match_pos != -1:
                         section_positions.append({'title': title, 'start': match_pos})
                         continue # Move to next title

                # For the rest, let's assume they are on a single line and at the start of that line.
                pattern = re.compile(r'^' + re.escape(title) + r'$', re.MULTILINE)
                match = pattern.search(text, pos=body_start_index)
                if match:
                    section_positions.append({'title': title, 'start': match.start(), 'end': match.end()})
                else:
                    print(f"Warning: Could not find section heading for '{title}'")

        except re.error as e:
            print(f"Regex error for title '{title}': {e}")
            continue

    # Sort sections by their start position
    section_positions.sort(key=lambda x: x.get('start', 0))

    # --- Second Pass: Extract content between headings ---
    document_content = {}
    for i, section in enumerate(section_positions):
        start_pos = section.get('end', section.get('start'))
        end_pos = len(text) # Default for the last section
        if i + 1 < len(section_positions):
            end_pos = section_positions[i+1].get('start', 0)

        document_content[section['title']] = text[start_pos:end_pos].strip()

    return document_content

with open('regulatory_documents/aps_112.txt', 'r', encoding='utf-8') as f:
    content = f.read()

parsed_data = parse_document(content)

if parsed_data:
    # Save the parsed data to a JSON file
    with open('regulatory_documents/aps_112.json', 'w', encoding='utf-8') as f:
        json.dump(parsed_data, f, indent=2, ensure_ascii=False)
    print("Parsed data saved to regulatory_documents/aps_112.json")

    # Final check
    if 'Attachment B – Risk weights for non-property exposures' in parsed_data and parsed_data['Attachment B – Risk weights for non-property exposures']:
        print("Successfully parsed Attachment B.")
    else:
        print("Error: Failed to parse Attachment B correctly.")
else:
    print("Failed to parse document.")