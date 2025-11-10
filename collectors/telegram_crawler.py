"""
Telegram leak channel collector.
Uses the Telegram API to read latest messages from monitored channels.
Requires TELEGRAM_BOT_TOKEN and TELEGRAM_CHANNELS in .env.
"""

import os
import time
from telethon import TelegramClient
from dotenv import load_dotenv
from app.tasks import process_new_finding

load_dotenv()

api_id = os.getenv("TELEGRAM_API_ID")
api_hash = os.getenv("TELEGRAM_API_HASH")
bot_token = os.getenv("TELEGRAM_BOT_TOKEN")
channels = os.getenv("TELEGRAM_CHANNELS", "").split(",")

RATE = 1
SLEEP = 1.0 / RATE


async def fetch_once(client_id="Demo Client"):
    print("[💬] Starting Telegram collector...")
    client = TelegramClient("dwms_session", api_id, api_hash).start(bot_token=bot_token)
    async with client:
        for channel in channels:
            try:
                async for msg in client.iter_messages(channel, limit=5):
                    if msg.message:
                        metadata = {"channel": channel, "msg_id": msg.id}
                        process_new_finding.delay(
                            client_id,
                            "telegram",
                            f"Telegram leak from {channel}",
                            msg.message,
                            metadata,
                        )
                print(f"[✅] Queued messages from {channel}")
            except Exception as e:
                print(f"[❌] Telegram error for {channel}: {e}")
            time.sleep(SLEEP)
