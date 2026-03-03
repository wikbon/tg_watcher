import sys
import os
from pathlib import Path

# Allow imports from project root
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from fastapi import FastAPI, Query
from fastapi.responses import FileResponse
from datetime import datetime
import sqlite3
from pydantic import BaseModel
from typing import Optional
from fastapi.middleware.cors import CORSMiddleware
from config import DB_NAME, WEB_HOST, WEB_PORT

app = FastAPI()

# Permissive CORS for local development
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

TEMPLATES_DIR = Path(__file__).resolve().parent / "templates"

class Message(BaseModel):
    chat_id: str
    message_id: str
    topic_id: Optional[str] = None
    topic_name: Optional[str] = None
    sender_id: str
    sender_name: Optional[str] = None
    timestamp: datetime
    message_text: Optional[str] = None
    reply_message_id: Optional[str] = None
    reply_message_text: Optional[str] = None
    sentiment: Optional[str] = None
    analysis: Optional[str] = None

@app.get("/", response_class=FileResponse)
async def index():
    return FileResponse(TEMPLATES_DIR / "index.html")

@app.get("/messages", response_model=list[Message])
async def get_messages(
    sender: Optional[str] = Query(None),
    topic: Optional[str] = Query(None),
    start_date: Optional[datetime] = Query(None),
    end_date: Optional[datetime] = Query(None),
    search: Optional[str] = Query(None),
    limit: int = 1000,
    offset: int = 0
):
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()

    query = '''
        SELECT
            chat_id,
            message_id,
            topic_id,
            topic_name,
            sender_id,
            COALESCE(sender_name, 'Unknown') as sender_name,
            timestamp,
            COALESCE(message_text, '') as message_text,
            reply_message_id,
            COALESCE(reply_message_text, '') as reply_message_text,
            sentiment,
            analysis
        FROM messages
    '''
    conditions = []
    params = []

    if sender:
        conditions.append("sender_name LIKE ?")
        params.append(f"%{sender}%")
    if topic:
        conditions.append("topic_name LIKE ?")
        params.append(f"%{topic}%")
    if start_date:
        conditions.append("timestamp >= ?")
        params.append(start_date.isoformat())
    if end_date:
        conditions.append("timestamp <= ?")
        params.append(end_date.isoformat())
    if search:
        conditions.append("message_text LIKE ?")
        params.append(f"%{search}%")

    if conditions:
        query += " WHERE " + " AND ".join(conditions)

    query += " ORDER BY timestamp DESC LIMIT ? OFFSET ?"
    params.extend([limit, offset])

    cursor.execute(query, params)
    results = cursor.fetchall()
    conn.close()

    return [dict(row) for row in results]

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host=WEB_HOST, port=WEB_PORT)
