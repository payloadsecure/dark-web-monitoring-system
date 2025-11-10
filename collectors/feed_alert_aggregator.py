"""
Feed & Alert Aggregator
Aggregates data from Have I Been Pwned, Leaks.is, Dehashed, and public RSS feeds.
"""

import os
import time
import requests
import feedparser
from dotenv import load_dotenv
from app.tasks import process_new_finding

load_dotenv()

HIBP_API = "https://haveibeenpwned.com/api/v3/breachedaccount/"
HIBP_KEY = os.getenv("HIBP_API_KEY", "")
DEHASHED_URL = "https://api.dehashed.com/search"
DEHASHED_USER = os.getenv("DEHASHED_USER", "")
DEHASHED_KEY = os.getenv("DEHASHED_KEY", "")
BREACH_DIR_URL = "https://breachdirectory.tk/api?query="
LEAKS_IS_URL = "https://leaks.is/api/query?q="
RSS_FEEDS = [
    "https://feeds.feedburner.com/TheHackersNews",
    "https://www.bleepingcomputer.com/feed/",
    "https://www.darkreading.com/rss.xml",
]

DEFAULT_EMAILS = os.getenv("MONITOR_EMAILS", "admin@example.com").split(",")
SLEEP = 3.0


def check_hibp(client_id="Demo Client"):
    if not HIBP_KEY:
        print("[⚠️] Skipping HIBP (no API key).")
        return

    headers = {"hibp-api-key": HIBP_KEY, "user-agent": "DWMS/1.0"}
    for email in DEFAULT_EMAILS:
        url = HIBP_API + email
        try:
            r = requests.get(url, headers=headers, timeout=20)
            if r.status_code == 200:
                for entry in r.json():
                    process_new_finding.delay(
                        client_id,
                        "feed_hibp",
                        f"HIBP Breach: {entry['Name']}",
                        str(entry),
                        {"email": email, "source": "HIBP"},
                    )
                    print(f"[✅] HIBP hit for {email}: {entry['Name']}")
            elif r.status_code == 404:
                print(f"[ℹ️] No HIBP breaches for {email}")
            else:
                print(f"[⚠️] HIBP returned {r.status_code} for {email}")
        except Exception as e:
            print(f"[❌] HIBP error for {email}: {e}")
        time.sleep(SLEEP)


def check_dehashed(client_id="Demo Client"):
    if not DEHASHED_USER or not DEHASHED_KEY:
        print("[⚠️] Skipping Dehashed (no credentials).")
        return

    for email in DEFAULT_EMAILS:
        try:
            r = requests.get(
                DEHASHED_URL,
                auth=(DEHASHED_USER, DEHASHED_KEY),
                params={"query": email},
                timeout=25,
            )
            if r.status_code == 200:
                data = r.json()
                if data.get("entries"):
                    for entry in data["entries"]:
                        process_new_finding.delay(
                            client_id,
                            "feed_dehashed",
                            f"Dehashed match: {email}",
                            str(entry),
                            {"source": "Dehashed", "email": email},
                        )
                        print(f"[✅] Dehashed result for {email}")
            else:
                print(f"[⚠️] Dehashed returned {r.status_code}")
        except Exception as e:
            print(f"[❌] Dehashed error for {email}: {e}")
        time.sleep(SLEEP)


def check_breach_directory(client_id="Demo Client"):
    for email in DEFAULT_EMAILS:
        try:
            url = BREACH_DIR_URL + email
            r = requests.get(url, timeout=20)
            if r.status_code == 200 and "Breached" in r.text:
                process_new_finding.delay(
                    client_id,
                    "feed_breachdirectory",
                    f"BreachDirectory hit for {email}",
                    r.text[:5000],
                    {"email": email},
                )
                print(f"[✅] BreachDirectory result for {email}")
        except Exception as e:
            print(f"[❌] BreachDirectory error for {email}: {e}")
        time.sleep(SLEEP)


def check_leaks_is(client_id="Demo Client"):
    for email in DEFAULT_EMAILS:
        try:
            url = LEAKS_IS_URL + email
            r = requests.get(url, timeout=20)
            if r.status_code == 200 and "results" in r.text:
                process_new_finding.delay(
                    client_id,
                    "feed_leaksis",
                    f"Leaks.is result for {email}",
                    r.text[:5000],
                    {"email": email},
                )
                print(f"[✅] Leaks.is match for {email}")
        except Exception as e:
            print(f"[❌] Leaks.is error for {email}: {e}")
        time.sleep(SLEEP)


def fetch_rss_feeds(client_id="Demo Client"):
    print("[📰] Checking RSS breach feeds...")
    for feed in RSS_FEEDS:
        try:
            f = feedparser.parse(feed)
            for entry in f.entries[:5]:
                process_new_finding.delay(
                    client_id,
                    "feed_rss",
                    f"RSS: {entry.title}",
                    entry.get("summary", "")[:5000],
                    {"source": feed, "link": entry.link},
                )
                print(f"[✅] Queued RSS: {entry.title}")
        except Exception as e:
            print(f"[❌] RSS error for {feed}: {e}")
        time.sleep(1.5)


def fetch_once(client_id="Demo Client"):
    check_hibp(client_id)
    check_dehashed(client_id)
    check_breach_directory(client_id)
    check_leaks_is(client_id)
    fetch_rss_feeds(client_id)
