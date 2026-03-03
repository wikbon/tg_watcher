import sys
import os
import asyncio

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from telethon import TelegramClient, functions
from config import API_ID, API_HASH, SESSION_NAME

async def get_topics():
    if len(sys.argv) < 2:
        print("Usage: python sub_chats_list_ids.py <chat_id>")
        sys.exit(1)

    chat_id = int(sys.argv[1])

    async with TelegramClient(SESSION_NAME, API_ID, API_HASH) as client:
        try:
            entity = await client.get_entity(chat_id)
        except Exception as e:
            print(f"Error: Could not access chat. Ensure you are a member.\n{e}")
            return

        print(f"Fetching topics from: {entity.title}")

        response = await client(functions.channels.GetForumTopicsRequest(
            channel=entity,
            offset_date=None,
            offset_id=0,
            offset_topic=0,
            limit=100
        ))

        if not response.topics:
            print("No topics found in this chat.")
            return

        print("Topics found:")
        for topic in response.topics:
            print(f"- Topic ID: {topic.id}, Title: {topic.title}")

if __name__ == "__main__":
    asyncio.run(get_topics())
