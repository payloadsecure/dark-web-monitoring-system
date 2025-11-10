from celery import Celery
from celery.schedules import crontab
import os

from collectors.onion_crawler import fetch_once as onion_fetch
from collectors.breach_forums_crawler import fetch_once as breach_fetch
from collectors.telegram_crawler import fetch_once as telegram_fetch
from collectors.paste_monitor import fetch_once as paste_fetch

from collectors.darkmarket_crawler import fetch_once as darkmarket_fetch
from collectors.social_breach_monitor import fetch_once as social_fetch
from collectors.deep_dump_crawler import fetch_once as dump_fetch
from collectors.feed_alert_aggregator import fetch_once as feed_fetch


CELERY_BROKER = os.getenv("REDIS_URL", "redis://redis:6379/0")
celery_app = Celery("dwms_scheduler", broker=CELERY_BROKER)


@celery_app.on_after_configure.connect
def setup_periodic_tasks(sender, **kwargs):
    # every 10 minutes
    sender.add_periodic_task(600.0, run_onion.s(), name="Onion crawl 10m")
    sender.add_periodic_task(900.0, run_breach.s(), name="Breach forums crawl 15m")
    sender.add_periodic_task(600.0, run_paste.s(), name="Paste monitor 10m")
    # every 30 minutes (async Telegram)
    sender.add_periodic_task(1800.0, run_telegram.s(), name="Telegram monitor 30m")
    sender.add_periodic_task(1800.0, run_darkmarket.s(), name="Dark Market crawl 30m")
    sender.add_periodic_task(1200.0, run_social.s(), name="Social Media Breach Monitor 20m")
    sender.add_periodic_task(2700.0, run_dump.s(), name="Deep/Dark Dump Crawl 45m")
    sender.add_periodic_task(3600.0, run_feeds.s(), name="Feed & Alert Aggregator 1h")
        

@celery_app.task
def run_onion():
    print("[🕒] Scheduled Onion crawl...")
    onion_fetch("Demo Client")


@celery_app.task
def run_breach():
    print("[🕒] Scheduled Breach Forum crawl...")
    breach_fetch("Demo Client")


@celery_app.task
def run_paste():
    print("[🕒] Scheduled Paste Monitor...")
    paste_fetch("Demo Client")


@celery_app.task
def run_telegram():
    print("[🕒] Scheduled Telegram Monitor...")
    import asyncio
    asyncio.run(telegram_fetch("Demo Client"))

@celery_app.task
def run_darkmarket():
    print("[🕒] Scheduled Dark Market crawl...")
    darkmarket_fetch("Demo Client")

@celery_app.task
def run_social():
    print("[🕒] Scheduled Social Breach Monitor...")
    social_fetch("Demo Client")

@celery_app.task
def run_dump():
    print("[🕒] Scheduled Deep/Dark Dump Crawl...")
    dump_fetch("Demo Client")

@celery_app.task
def run_feeds():
    print("[🕒] Scheduled Feed & Alert Aggregator...")
    feed_fetch("Demo Client")
