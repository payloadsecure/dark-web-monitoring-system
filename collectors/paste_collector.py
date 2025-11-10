"""
Paste collector (example). Add or replace PASTE_SOURCES with legal, allowed public paste raw endpoints.
This script demonstrates the collector pattern. It should be run periodically (cron) or as a scheduled job.
"""

import time, os, requests
from dotenv import load_dotenv
load_dotenv()

RATE_LIMIT = float(os.getenv("DEFAULT_RATE_LIMIT_PER_DOMAIN", "1.0"))
SLEEP = 1.0 / RATE_LIMIT

# Replace with safe public raw paste endpoints for testing
PASTE_SOURCES = [
    # Example placeholder - replace prior to production usage
    # "https://pastebin.com/raw/XXXXXXXX",
]

from app.tasks import process_new_finding

def run_once(client_id="demo-client"):
    for url in PASTE_SOURCES:
        try:
            r = requests.get(url, timeout=15)
            if r.status_code == 200:
                content = r.text
                title = url
                process_new_finding.delay(client_id, "paste", title, content, {"source_url": url})
        except Exception as e:
            print("paste_collector error", e)
        time.sleep(SLEEP)

if __name__ == "__main__":
    run_once()
