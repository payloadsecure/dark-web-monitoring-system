"""
Paste site monitor (e.g. Pastebin, Ghostbin).
Fetches recent pastes and queues for hybrid processing.
"""

import os
import time
import requests
from dotenv import load_dotenv
from app.tasks import process_new_finding

load_dotenv()

RATE = 0.5
SLEEP = 1.0 / RATE

PASTE_SOURCES = [
    "https://pastebin.com/archive",  # public index (use only if allowed)
]

HEADERS = {"User-Agent": "DWMS-PasteMonitor/1.0"}


def fetch_once(client_id="Demo Client"):
    print("[📄] Starting Paste Monitor...")
    for url in PASTE_SOURCES:
        try:
            r = requests.get(url, headers=HEADERS, timeout=30)
            if r.status_code == 200:
                lines = r.text.splitlines()[:10]
                for line in lines:
                    content = f"Potential paste leak snippet:\n{line}"
                    metadata = {"source": url}
                    process_new_finding.delay(client_id, "paste_monitor", "Paste Leak", content, metadata)
                print(f"[✅] Queued paste content from {url}")
            else:
                print(f"[⚠️] Non-200 status {r.status_code} from {url}")
        except Exception as e:
            print(f"[❌] Paste monitor error for {url}: {e}")
        time.sleep(SLEEP)
