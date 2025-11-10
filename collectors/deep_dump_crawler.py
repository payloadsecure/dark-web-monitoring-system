"""
Deep/Dark Dump Crawler
Scans file dump repositories, hidden leak directories, and file-sharing sites.
Uses Tor proxy for .onion sources and direct HTTP for clearnet ones.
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

# You can expand this with real dump sites you're authorized to monitor
DUMP_SOURCES = [
    "http://exampledump.onion/",
    "https://rentry.co/",
    "https://ghostbin.com/",
]

TARGET_EXTENSIONS = [".sql", ".zip", ".txt", ".csv", ".json"]


def fetch_once(client_id="Demo Client"):
    print("[🧠] Starting Deep/Dark Dump Crawler...")
    for url in DUMP_SOURCES:
        proxies = PROXIES if ".onion" in url else None
        try:
            r = requests.get(url, proxies=proxies, timeout=45)
            if r.status_code == 200:
                soup = BeautifulSoup(r.text, "html.parser")
                links = [a.get("href") for a in soup.find_all("a") if a.get("href")]

                for link in links:
                    if any(link.lower().endswith(ext) for ext in TARGET_EXTENSIONS):
                        full_url = link if link.startswith("http") else os.path.join(url, link)
                        metadata = {"url": full_url, "source_page": url}
                        content = f"Potential leaked file found: {full_url}"

                        process_new_finding.delay(
                            client_id, "deep_dump", f"Leak file found at {url}", content, metadata
                        )
                        print(f"[✅] Found and queued dump: {full_url}")
            else:
                print(f"[⚠️] Non-200 for {url} -> {r.status_code}")
        except Exception as e:
            print(f"[❌] Dump crawler error for {url}: {e}")
        time.sleep(SLEEP)
