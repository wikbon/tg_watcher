# Utility Scripts

Helper scripts for Telegram chat discovery and media management.

## list_ids.py

Lists all Telegram chats/groups you're a member of with their IDs. Use this to find the `TELEGRAM_CHAT_ID` for your `.env` file.

```bash
uv run python scripts/list_ids.py
```

## sub_chats_list_ids.py

Lists all forum topics within a specific chat group.

```bash
uv run python scripts/sub_chats_list_ids.py <chat_id>
```

## download_from_topics.py

Downloads videos and PDFs from a Telegram chat. Skips already-downloaded files.

```bash
uv run python scripts/download_from_topics.py <chat_id> [download_folder]
```

The download folder defaults to `downloads/` if not specified.
