import sqlite3
from datetime import datetime
from config import DB_NAME

def init_db():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    
    # Create messages table with final schema
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS messages (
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
    
    # Create checkpoints table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS checkpoints (
            chat_id TEXT NOT NULL,
            topic_id TEXT,
            last_processed_id INTEGER NOT NULL,
            updated_at DATETIME DEFAULT CURRENT_TIMESTAMP,
            PRIMARY KEY (chat_id, topic_id)
        )
    ''')
    
    conn.commit()
    conn.close()

def insert_message(chat_id, message_data):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    try:
        cursor.execute('''
            INSERT OR IGNORE INTO messages 
            (chat_id, message_id, topic_id, topic_name, sender_id, sender_name, timestamp, message_text, reply_message_id, reply_message_text)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            str(chat_id),
            str(message_data.get('message_id')),
            str(message_data.get('topic_id', '')),  # Handle existing data
            message_data.get('topic_name', ''),     # Renamed from 'topic'
            str(message_data.get('sender_id')),
            message_data.get('sender_name'),
            message_data.get('timestamp').isoformat(),
            message_data.get('text'),
            message_data.get('reply_to_msg_id', ''),
            message_data.get('reply_message_text', '')
        ))
        conn.commit()
    except sqlite3.Error as e:
        print(f"Database error: {e}")
    finally:
        conn.close()

def get_checkpoints(chat_id, topic_id):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    if topic_id is None:
        query = "SELECT last_processed_id FROM checkpoints WHERE chat_id = ? AND topic_id IS NULL"
        cursor.execute(query, (chat_id,))
    else:
        query = "SELECT last_processed_id FROM checkpoints WHERE chat_id = ? AND topic_id = ?"
        cursor.execute(query, (chat_id, topic_id))
    result = cursor.fetchone()
    if result is None:
        checkpoint = get_initial_checkpoint(chat_id, topic_id)
        if topic_id is None:
            insert_query = "INSERT INTO checkpoints (chat_id, topic_id, last_processed_id) VALUES (?, NULL, ?)"
            cursor.execute(insert_query, (chat_id, checkpoint))
        else:
            insert_query = "INSERT INTO checkpoints (chat_id, topic_id, last_processed_id) VALUES (?, ?, ?)"
            cursor.execute(insert_query, (chat_id, topic_id, checkpoint))
        conn.commit()
        result = (checkpoint,)
    conn.close()
    return int(result[0]) if result else 0

def update_checkpoint(chat_id, topic_id, new_last_id):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO checkpoints (chat_id, topic_id, last_processed_id)
        VALUES (?, ?, ?)
        ON CONFLICT(chat_id, topic_id) DO UPDATE SET 
            last_processed_id = excluded.last_processed_id,
            updated_at = CURRENT_TIMESTAMP
    """, (chat_id, topic_id, new_last_id))
    conn.commit()
    conn.close()

def get_initial_checkpoint(chat_id, topic_id):
    conn = sqlite3.connect(DB_NAME)
    query = "SELECT MAX(message_id) FROM messages WHERE chat_id = ? AND topic_id = ?"
    cursor = conn.cursor()
    cursor.execute(query, (chat_id, topic_id))
    result = cursor.fetchone()
    conn.close()
    return result[0] if result and result[0] is not None else 0

if __name__ == "__main__":
    init_db()
    print("✅ Database initialized")
