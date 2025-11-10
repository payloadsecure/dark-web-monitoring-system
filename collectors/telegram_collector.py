"""
Telegram collector skeleton using Telethon (public channels only).
To use, set TELETHON_API_ID, TELETHON_API_HASH and TELETHON_PHONE in .env and set TELEGRAM_ENABLED=true.
"""

import os
from dotenv import load_dotenv
load_dotenv()

API_ID = os.getenv("TELETHON_API_ID")
API_HASH = os.getenv("TELETHON_API_HASH")
PHONE = os.getenv("TELETHON_PHONE")
ENABLED = os.getenv("TELEGRAM_ENABLED","false").lower() in ("1","true","yes")

if ENABLED:
    from telethon import TelegramClient, events
    from app.tasks import process_new_finding

def start(client_id="demo-client", channels=None):
    if not ENABLED:
        print("Telegram collector disabled (set TELEGRAM_ENABLED=true)")
        return
    client = TelegramClient('dwms_telethon', int(API_ID), API_HASH)
    @client.on(events.NewMessage(chats=channels))
    async def handler(event):
        text = event.message.message or ""
        title = getattr(event.chat, "title", "telegram")
        process_new_finding.delay(client_id, "telegram", title, text, {"chat_id": event.chat_id})
    client.start(phone=PHONE)
    print("Telegram collector started")
    client.run_until_disconnected()

if __name__ == "__main__":
    start()
