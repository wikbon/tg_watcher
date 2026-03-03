import sys
import os
import asyncio

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from telethon import TelegramClient
from config import API_ID, API_HASH, SESSION_NAME

async def list_chats():
    async with TelegramClient(SESSION_NAME, API_ID, API_HASH) as client:
        dialogs = await client.get_dialogs()
        for chat in dialogs:
            print(f"Name: {chat.name}, ID: {chat.id}")

if __name__ == "__main__":
    asyncio.run(list_chats())
