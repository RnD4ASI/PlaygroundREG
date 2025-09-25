import json
import os
import re

def create_topic_index():
    """
    Creates a topic-based index from the parsed regulation JSON files.
    """
    topics = {
        "Property Exposures": ["property exposure", "residential property", "commercial property", "lvr", "loan-to-valuation"],
        "Non-Property Exposures": ["sovereign exposure", "bank exposure", "corporate exposure", "sme", "retail exposure"],
        "Off-Balance Sheet": ["off-balance sheet", "commitment", "ccf", "credit conversion factor"],
        "Unsettled Transactions": ["unsettled", "failed transaction", "dvp", "delivery-versus-payment"],
        "Defaulted Exposures": ["defaulted exposure", "non-performing"],
        "Credit Ratings": ["ecai", "external credit assessment institution", "credit rating"],
        "Collateral": ["collateral", "sft", "securities financing transaction", "haircut"],
        "Netting": ["netting", "netting agreement", "close-out netting"],
        "Guarantees": ["guarantee", "guarantor"],
        "Credit Derivatives": ["credit derivative", "credit default swap", "cds"]
    }

    index = {topic: [] for topic in topics}
    regulations_dir = 'regulations'

    for filename in os.listdir(regulations_dir):
        if filename.endswith('.json'):
            filepath = os.path.join(regulations_dir, filename)
            with open(filepath, 'r') as f:
                data = json.load(f)

            for item in data:
                text_to_search = item.get('text', '').lower()
                attachment_to_search = item.get('attachment', '').lower()

                for topic, keywords in topics.items():
                    # Search in attachment title first
                    if any(re.search(r'\b' + keyword + r'\b', attachment_to_search) for keyword in keywords):
                        index[topic].append({
                            "regulation": item.get('regulation'),
                            "attachment": item.get('attachment'),
                            "paragraph": item.get('paragraph'),
                            "text": item.get('text')
                        })
                        continue # Move to the next topic to avoid double counting

                    # Then search in the text
                    if any(re.search(r'\b' + keyword + r'\b', text_to_search) for keyword in keywords):
                        index[topic].append({
                            "regulation": item.get('regulation'),
                            "attachment": item.get('attachment'),
                            "paragraph": item.get('paragraph'),
                            "text": item.get('text')
                        })

    # Remove duplicates
    for topic in index:
        unique_entries = []
        seen = set()
        for entry in index[topic]:
            # Create a unique identifier for each entry
            identifier = (entry['regulation'], entry['attachment'], entry['paragraph'], entry['text'])
            if identifier not in seen:
                unique_entries.append(entry)
                seen.add(identifier)
        index[topic] = unique_entries

    with open('topic_index.json', 'w') as f:
        json.dump(index, f, indent=4)

    print("Successfully created topic_index.json")

if __name__ == '__main__':
    create_topic_index()
