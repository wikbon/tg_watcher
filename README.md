# Telegram Watcher

Collects messages from Telegram forum groups and provides a web interface for browsing them.

## Features

- Async message collection via Telethon
- Incremental sync with checkpoint-based resumption (picks up where it left off)
- SQLite storage with forum topic support
- FastAPI REST API with multi-field filtering (sender, topic, date range, text search)
- Web interface for message exploration
- Utility scripts for chat discovery and media download

## Prerequisites

- Python 3.13+
- [uv](https://docs.astral.sh/uv/) package manager
- Telegram API credentials from https://my.telegram.org/apps

## Setup

```bash
git clone <repo-url>
cd telegram_watcher

# Copy and fill in your credentials
cp .env.example .env
# Edit .env with your TELEGRAM_API_ID, TELEGRAM_API_HASH, and TELEGRAM_CHAT_ID

# Install dependencies
uv sync
```

## Usage

### Collect messages

```bash
uv run python telethon_reader.py
```

On first run, Telethon will prompt for your phone number and auth code. Subsequent runs reuse the session file.

The collector syncs all forum topics incrementally — it remembers the last message ID per topic and only fetches new messages.

### Browse messages (web)

```bash
uv run uvicorn web.main:app
```

Open http://localhost:8000 to use the web interface. Filter by sender, topic, or search text.

### API

`GET /messages` with optional query parameters:

| Parameter | Type | Description |
|-----------|------|-------------|
| `sender` | string | Filter by sender name (partial match) |
| `topic` | string | Filter by topic name (partial match) |
| `start_date` | datetime | Messages after this date |
| `end_date` | datetime | Messages before this date |
| `search` | string | Full-text search in message body |
| `limit` | int | Max results (default: 1000) |
| `offset` | int | Pagination offset |

### Utility scripts

```bash
# List all your Telegram chats and their IDs
uv run python scripts/list_ids.py

# List forum topics in a specific chat
uv run python scripts/sub_chats_list_ids.py <chat_id>

# Download videos and PDFs from a chat
uv run python scripts/download_from_topics.py <chat_id> [download_folder]

# Extract a user's messages to JSON
uv run python extract_users_messages.py <sender_name>

# Count words in an exported JSON file
uv run python count_words.py <json_file>
```

## Project Structure

```
telegram_watcher/
├── config.py                 # Central configuration (reads .env)
├── telethon_reader.py        # Main message collector
├── db.py                     # SQLite database layer
├── extract_users_messages.py # Export user messages to JSON
├── count_words.py            # Word count utility
├── scripts/
│   ├── list_ids.py               # List Telegram chats
│   ├── sub_chats_list_ids.py     # List forum topics
│   └── download_from_topics.py   # Download media files
└── web/
    ├── main.py               # FastAPI app
    └── templates/
        └── index.html        # Web viewer
```

## Environment Variables

| Variable | Required | Default | Description |
|----------|----------|---------|-------------|
| `TELEGRAM_API_ID` | Yes | - | Telegram API ID |
| `TELEGRAM_API_HASH` | Yes | - | Telegram API Hash |
| `TELEGRAM_CHAT_ID` | Yes | `0` | Target forum chat ID |
| `TELEGRAM_SESSION_NAME` | No | `telethon_reader_session` | Telethon session file name |
| `TELEGRAM_DB_NAME` | No | `telegram_messages.db` | SQLite database file name |
| `WEB_HOST` | No | `0.0.0.0` | Web server bind address |
| `WEB_PORT` | No | `8000` | Web server port |

## Database Schema

### messages
| Column | Type | Description |
|--------|------|-------------|
| chat_id | TEXT | Telegram chat ID |
| message_id | TEXT | Message ID (unique per chat) |
| topic_id | TEXT | Forum topic ID |
| topic_name | TEXT | Forum topic title |
| sender_id | TEXT | Sender's Telegram ID |
| sender_name | TEXT | Sender's username |
| timestamp | DATETIME | Message timestamp |
| message_text | TEXT | Message content |
| reply_message_id | TEXT | ID of replied-to message |
| reply_message_text | TEXT | Text of replied-to message |
| sentiment | TEXT | Reserved for analysis |
| analysis | TEXT | Reserved for analysis |

### checkpoints
| Column | Type | Description |
|--------|------|-------------|
| chat_id | TEXT | Telegram chat ID |
| topic_id | TEXT | Forum topic ID |
| last_processed_id | INTEGER | Last synced message ID |
| updated_at | DATETIME | Last update timestamp |

## License

MIT
