from telethon import TelegramClient, functions
import asyncio
from db import init_db, insert_message, get_checkpoints, update_checkpoint
from config import API_ID, API_HASH, SESSION_NAME, CHAT_ID

async def read_topic():
    if CHAT_ID == 0:
        print("Error: TELEGRAM_CHAT_ID not set in .env")
        return

    init_db()

    async with TelegramClient(SESSION_NAME, API_ID, API_HASH) as client:
        try:
            entity = await client.get_entity(CHAT_ID)
            print(f"Connected to: {entity.title}")
        except Exception as e:
            print(f"Connection failed: {e}")
            return

        topics = await client(functions.channels.GetForumTopicsRequest(
            channel=entity,
            offset_date=None,
            offset_id=0,
            offset_topic=0,
            limit=100
        ))

        if not topics.topics:
            print("No topics found")
            return

        for topic in topics.topics:
            count = 0
            offset_id = get_checkpoints(CHAT_ID, topic.id)
            async for message in client.iter_messages(
                entity,
                limit=None,
                reverse=True,
                reply_to=topic.id,
                offset_id=offset_id
            ):
                reply_message = None
                if message.is_reply:
                    try:
                        reply_message = await message.get_reply_message()
                    except Exception as e:
                        print(f"Error getting reply message: {str(e)}")

                message_data = {
                    'message_id': message.id,
                    'topic_id': topic.id,
                    'topic_name': topic.title,
                    'sender_id': message.sender_id,
                    'sender_name': getattr(message.sender, 'username', None),
                    'timestamp': message.date,
                    'text': message.text,
                    'reply_to_msg_id': message.reply_to_msg_id if message.is_reply else None,
                    'reply_message_text': reply_message.text if reply_message else None,
                }
                insert_message(CHAT_ID, message_data)
                if message.id > offset_id:
                    update_checkpoint(CHAT_ID, topic.id, message.id)
                count += 1
            print(f"  {topic.title}: {count} messages")

if __name__ == "__main__":
    asyncio.run(read_topic())
