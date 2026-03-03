import sqlite3
import sys
import re
import json
from config import DB_NAME

def sanitize_table_name(name):
    """
    Replace any non-alphanumeric characters with underscores.
    This ensures the table name is safe to use in SQL statements.
    """
    return re.sub(r'\W+', '_', name)

def extract_person_messages_by_name(sender_name):
    """
    Creates a table named '<sender_name>_messages' (sanitized)
    and copies all messages from the main 'messages' table where 
    sender_name matches the provided sender_name.
    """
    safe_name = sanitize_table_name(sender_name)
    table_name = f"{safe_name}_messages"
    
    with sqlite3.connect(DB_NAME) as conn:
        cursor = conn.cursor()
        # Create the new table if it doesn't exist.
        cursor.execute(f'''
            CREATE TABLE IF NOT EXISTS {table_name} (
                chat_id TEXT NOT NULL,
                message_id TEXT NOT NULL,
                topic_id TEXT,
                topic_name TEXT,
                sender_id TEXT NOT NULL,
                sender_name TEXT,
                timestamp DATETIME NOT NULL,
                message_text TEXT,
                reply_message_id TEXT,
                reply_message_text TEXT,
                sentiment TEXT,
                analysis TEXT,
                UNIQUE(chat_id, message_id)
            )
        ''')
        # Insert messages from main table where sender_name matches.
        cursor.execute(f'''
            INSERT OR IGNORE INTO {table_name}
            SELECT * FROM messages WHERE sender_name = ?
        ''', (sender_name,))
        conn.commit()
    
    print(f"Extracted messages for sender '{sender_name}' into table '{table_name}'.")
    return table_name

def export_person_messages_to_json(table_name, sender_name):
    """
    Reads all rows from the specified table and exports them as JSON.
    The JSON file will be named '<sanitized_sender_name>_messages.json'.
    """
    with sqlite3.connect(DB_NAME) as conn:
        conn.row_factory = sqlite3.Row  # So we can get dict-like rows.
        cursor = conn.cursor()
        cursor.execute(f"SELECT * FROM {table_name}")
        rows = cursor.fetchall()
        # Convert rows to a list of dictionaries.
        data = [dict(row) for row in rows]
    
    # Define output file name based on sanitized sender_name.
    safe_name = sanitize_table_name(sender_name)
    output_file = f"{safe_name}_messages.json"
    
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=4)
    
    print(f"Exported messages from table '{table_name}' to JSON file '{output_file}'.")

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python extract_messages.py <sender_nickname>")
        sys.exit(1)
    
    sender_name = sys.argv[1]
    # Step 1: Extract messages and create the new table.
    table_name = extract_person_messages_by_name(sender_name)
    # Step 2: Export the new table's data to a JSON file.
    export_person_messages_to_json(table_name, sender_name)
