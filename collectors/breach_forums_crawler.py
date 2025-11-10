"""
Breach Forums crawler (surface or dark version).
This collector fetches new posts or threads from breach forums that you are legally authorized to monitor.
"""

import os
import time
import requests
from bs4 import BeautifulSoup
from dotenv import load_dotenv
from app.tasks import process_new_finding

load_dotenv()

RATE = float(os.getenv("DEFAULT_RATE_LIMIT_PER_DOMAIN", "0.5"))
SLEEP = 1.0 / RATE

# Replace these URLs with allowed breach forums
BREACH_FORUMS = [
    "https://breachforums.st",  # sample placeholder
]

HEADERS = {"User-Agent": "DWMS-BreachForumBot/1.0"}


def fetch_once(client_id="Demo Client"):
    print("[🌐] Starting Breach Forums collector...")
    for url in BREACH_FORUMS:
        try:
            r = requests.get(url, headers=HEADERS, timeout=45)
            if r.status_code == 200:
                soup = BeautifulSoup(r.text, "html.parser")
                threads = soup.find_all("a")
                for link in threads[:5]:  # Limit for testing
                    title = link.text.strip() or "Untitled Post"
                    href = link.get("href")
                    metadata = {"url": href or url}
                    content = f"Possible breach thread found: {title}\nURL: {href}"

                    process_new_finding.delay(client_id, "breach_forum", title, content, metadata)
                print(f"[✅] Queued data from {url} for hybrid processing")
            else:
                print(f"[⚠️] Non-200 status {r.status_code} for {url}")
        except Exception as e:
            print(f"[❌] Breach forum collector error for {url}: {e}")
        time.sleep(SLEEP)
