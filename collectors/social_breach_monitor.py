"""
Social Breach Monitor
Scans Twitter/X (via API or Nitter), Telegram, and other open sources for breach-related keywords.
"""

import os
import time
import requests
from dotenv import load_dotenv
from app.tasks import process_new_finding

load_dotenv()

# --- Configuration ---
RATE = 0.2  # requests per second
SLEEP = 1.0 / RATE
SOCIAL_KEYWORDS = [
    "data leak",
    "database dump",
    "breach",
    "credentials leaked",
    "hacked",
]

# Use Nitter (privacy-preserving Twitter mirror) if no Twitter API configured
NITTER_URL = os.getenv("NITTER_URL", "https://nitter.net/search?f=tweets&q={keyword}")

TELEGRAM_KEYWORDS = SOCIAL_KEYWORDS  # reuse same list


def scan_twitter(client_id="Demo Client"):
    print("[🐦] Starting Twitter/Nitter breach keyword scan...")
    for kw in SOCIAL_KEYWORDS:
        url = NITTER_URL.format(keyword=kw.replace(" ", "+"))
        try:
            r = requests.get(url, timeout=30)
            if r.status_code == 200:
                snippet = r.text[:5000]
                metadata = {"platform": "twitter", "keyword": kw, "source": url}
                process_new_finding.delay(client_id, "social_breach", f"Twitter mention: {kw}", snippet, metadata)
                print(f"[✅] Queued Twitter keyword '{kw}' for processing")
            else:
                print(f"[⚠️] Twitter/Nitter non-200: {r.status_code} for {kw}")
        except Exception as e:
            print(f"[❌] Error fetching Twitter/Nitter for {kw}: {e}")
        time.sleep(SLEEP)


def scan_telegram(client_id="Demo Client"):
    """
    Optional lightweight Telegram text search
    (only works if Telegram API is configured).
    """
    from telethon import TelegramClient

    api_id = os.getenv("TELEGRAM_API_ID")
    api_hash = os.getenv("TELEGRAM_API_HASH")
    bot_token = os.getenv("TELEGRAM_BOT_TOKEN")
    channels = os.getenv("TELEGRAM_CHANNELS", "").split(",")

    if not api_id or not api_hash:
        print("[⚠️] Telegram credentials not configured, skipping.")
        return

    print("[💬] Starting Telegram keyword scan...")
    client = TelegramClient("dwms_social_scan", api_id, api_hash).start(bot_token=bot_token)

    async def run_scan():
        async with client:
            for channel in channels:
                try:
                    async for msg in client.iter_messages(channel, limit=10):
                        for kw in TELEGRAM_KEYWORDS:
                            if msg.message and kw.lower() in msg.message.lower():
                                metadata = {"channel": channel, "keyword": kw, "msg_id": msg.id}
                                process_new_finding.delay(client_id, "telegram_breach", f"Keyword match: {kw}", msg.message, metadata)
                                print(f"[✅] Telegram keyword '{kw}' found in {channel}")
                    time.sleep(SLEEP)
                except Exception as e:
                    print(f"[❌] Telegram keyword error in {channel}: {e}")

    import asyncio
    asyncio.run(run_scan())


def fetch_once(client_id="Demo Client"):
    scan_twitter(client_id)
    try:
        scan_telegram(client_id)
    except Exception:
        pass
