"""
Onion crawler example.
Uses Tor SOCKS5h proxy configured via .env (TOR_SOCKS5).
Only crawl legal and permitted onion targets.

This collector works in hybrid mode:
 - Every fetched post/page is sent to Celery (process_new_finding)
 - Raw data gets stored in `raw_items`
 - Matched, client-relevant data gets stored in `findings`
"""

import os
import time
import requests
from dotenv import load_dotenv
from app.tasks import process_new_finding

load_dotenv()

# Tor proxy (Docker service torproxy exposes port 9050)
TOR_SOCKS = os.getenv("TOR_SOCKS5", "torproxy:9050")
PROXIES = {
    "http": f"socks5h://{TOR_SOCKS}",
    "https": f"socks5h://{TOR_SOCKS}",
}

# Rate limiting (requests per second)
RATE = float(os.getenv("DEFAULT_RATE_LIMIT_PER_DOMAIN", "0.5"))
SLEEP = 1.0 / RATE

# Replace below with onion URLs you are legally authorized to monitor
ONION_SEEDS = [
    # "http://exampleonionaddress.onion/",
    "http://example.com",  # harmless, public domain test
]

def fetch_once(client_id="demo-client"):
    """
    Crawl all known ONION_SEEDS once.
    For each accessible page:
      -> Send content to Celery for hybrid storage + matching.
    """
    if not ONION_SEEDS:
        print("[⚠️] No ONION_SEEDS configured. Please update collectors/onion_crawler.py.")
        return

    for url in ONION_SEEDS:
        print(f"[🌐] Fetching: {url}")
        for attempt in range(3):
            try:
                r = requests.get(url, proxies=PROXIES, timeout=45)
                if r.status_code == 200:
                    content = r.text[:20000] + " This is a test modification."
                    metadata = {
                        "url": url,
                        "status_code": r.status_code,
                        "content_length": len(content),
                    }

                    # ✅ Send to Celery hybrid pipeline
                    process_new_finding.delay(
                        client_id,
                        "onion",
                        f"Leak from {url}",
                        content,
                        metadata
                    )
                    print(f"[✅] Queued {url} for {client_id} hybrid processing")
                    break  # success, stop retrying
                else:
                    print(f"[⚠️] Non-200 status: {r.status_code} for {url}")
                    break

            except Exception as e:
                print(f"[❌] Error fetching {url} (attempt {attempt+1}/3): {e}")
                time.sleep(5)

        # Rate limit between onion domains
        time.sleep(SLEEP)


if __name__ == "__main__":
    fetch_once()
