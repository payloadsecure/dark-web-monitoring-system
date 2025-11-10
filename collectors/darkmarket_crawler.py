"""
Dark Web Market crawler.
Uses Tor proxy to connect to .onion markets for legal monitoring.
"""

import os
import time
import requests
from bs4 import BeautifulSoup
from dotenv import load_dotenv
from app.tasks import process_new_finding

load_dotenv()

TOR_SOCKS = os.getenv("TOR_SOCKS5", "torproxy:9050")
PROXIES = {
    "http": f"socks5h://{TOR_SOCKS}",
    "https": f"socks5h://{TOR_SOCKS}",
}

RATE = float(os.getenv("DEFAULT_RATE_LIMIT_PER_DOMAIN", "0.5"))
SLEEP = 1.0 / RATE

# Replace below with monitored .onion markets you're authorized to crawl
DARK_MARKETS = [
    "http://exampleonionmarket.onion/",
]


def fetch_once(client_id="Demo Client"):
    print("[🕸️] Starting Dark Market crawler...")
    for url in DARK_MARKETS:
        try:
            r = requests.get(url, proxies=PROXIES, timeout=45)
            if r.status_code == 200:
                soup = BeautifulSoup(r.text, "html.parser")
                snippets = soup.get_text()[:5000]
                metadata = {"url": url, "status_code": r.status_code}

                process_new_finding.delay(client_id, "darkmarket", f"Dark Market listing from {url}", snippets, metadata)
                print(f"[✅] Queued {url} for hybrid processing")
            else:
                print(f"[⚠️] Non-200 status {r.status_code} for {url}")
        except Exception as e:
            print(f"[❌] Dark Market error for {url}: {e}")
        time.sleep(SLEEP)
