import json
import sys

def count_words_in_json(json_filename):
    with open(json_filename, 'r', encoding='utf-8') as f:
        data = json.load(f)

    total_words = 0
    for entry in data:
        text = entry.get('message_text', '')
        if text:
            words = text.split()
            total_words += len(words)
    return total_words

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python count_words.py <json_file>")
        sys.exit(1)
    filename = sys.argv[1]
    total = count_words_in_json(filename)
    print(f"Total words in 'message_text' fields: {total}")
