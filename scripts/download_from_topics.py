import sys
import os
import asyncio

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from telethon import TelegramClient
from config import API_ID, API_HASH, SESSION_NAME

async def download_files():
    if len(sys.argv) < 2:
        print("Usage: python download_from_topics.py <chat_id> [download_folder]")
        sys.exit(1)

    chat_id = int(sys.argv[1])
    download_folder = sys.argv[2] if len(sys.argv) > 2 else "downloads"
    os.makedirs(download_folder, exist_ok=True)

    async with TelegramClient(SESSION_NAME, API_ID, API_HASH) as client:
        try:
            entity = await client.get_entity(chat_id)
        except Exception as e:
            print(f"Error: Could not access chat. Ensure you are a member.\n{e}")
            return

        print(f"Downloading videos & PDFs from: {entity.title}")

        async for message in client.iter_messages(entity):
            if message.video or (message.document and message.document.mime_type == "application/pdf"):
                original_name = message.file.name if message.file and message.file.name else "file"

                timestamp = message.date.strftime("%Y-%m-%d_%H-%M-%S")
                file_extension = os.path.splitext(original_name)[-1] if "." in original_name else ".unknown"
                unique_name = f"{timestamp}{file_extension}"

                safe_name = "".join(c if c.isalnum() or c in "._-" else "_" for c in unique_name)

                save_path = os.path.join(download_folder, safe_name)

                if os.path.exists(save_path):
                    print(f"Skipping already downloaded: {safe_name}")
                    continue

                file_path = await message.download_media(file=save_path)
                print(f"Downloaded: {file_path}")

if __name__ == "__main__":
    asyncio.run(download_files())
