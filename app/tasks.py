from celery import Celery
import os
from dotenv import load_dotenv
from sqlalchemy.orm import Session
from sqlalchemy import func
from .db import SessionLocal
from .models import Finding, RawItem, Client
from .matching import content_hash, index_to_opensearch, search_similar

load_dotenv()

# Celery configuration
CELERY_BROKER = os.getenv("REDIS_URL", "redis://redis:6379/0")
celery_app = Celery("dwms", broker=CELERY_BROKER)
celery_app.conf.result_backend = CELERY_BROKER
celery_app.conf.broker_connection_retry_on_startup = True


@celery_app.task(bind=True, name="app.tasks.process_new_finding")
def process_new_finding(self, client_id, source, title, content, metadata=None):
    """
    Handles a new potential finding:
      1️⃣ Resolve readable client_id (e.g. 'demo-client') → UUID automatically
      2️⃣ Save raw intelligence in RawItem
      3️⃣ Deduplicate and match against known client data
      4️⃣ Store in Findings if relevant
    """
    session: Session = SessionLocal()
    try:
        # 🔍 Step 1: Resolve client (UUID, name, or normalized form)
        normalized_ref = client_id.strip().replace("-", " ").lower()

        client = session.query(Client).filter(
            (Client.id == client_id)
            | (Client.name.ilike(client_id))
            | (func.lower(Client.name) == normalized_ref)
            | (func.replace(func.lower(Client.name), " ", "") == normalized_ref.replace(" ", ""))
        ).first()

        if not client:
            print(f"[❌] Client lookup failed for '{client_id}' — skipping task.")
            return {"status": "client_not_found", "client_id": client_id}

        resolved_client_id = client.id

        # ✅ Step 2: Store raw intelligence (hybrid model)
        raw_entry = RawItem(
            source=source,
            url=metadata.get("url") if metadata else None,
            raw_text=content,
            raw_metadata=metadata or {},
        )
        session.add(raw_entry)
        session.commit()

        # ✅ Step 3: Deduplication
        dedup = content_hash(content)
        existing = (
            session.query(Finding)
            .filter_by(dedup_hash=dedup, client_id=resolved_client_id)
            .first()
        )
        if existing:
            print(f"[⚠️] Duplicate ignored for {client.name}")
            return {"status": "duplicate", "existing_id": existing.id}

        # ✅ Step 4: Optional fuzzy similarity via OpenSearch
        score = 1.0
        try:
            similar = search_similar(content, top_k=5)
            if similar:
                score = float(similar[0].get("score", 1))
            score += min(len(content) / 200.0, 50)
        except Exception as e:
            print("OpenSearch search error:", e)

        # ✅ Step 5: Insert new Finding
        f = Finding(
            client_id=resolved_client_id,
            source=source,
            title=title or "",
            content=content,
            dedup_hash=dedup,
            score=score,
            status="new",
        )
        session.add(f)
        session.commit()
        session.refresh(f)

        # ✅ Step 6: Index into OpenSearch
        try:
            index_to_opensearch(
                {
                    "id": f.id,
                    "client_id": resolved_client_id,
                    "source": source,
                    "title": title,
                    "content": content,
                    "score": score,
                    "created_at": str(f.created_at),
                }
            )
        except Exception as e:
            print("OpenSearch index error:", e)

        print(f"[✅] Finding stored for {client.name} (score={score:.2f})")
        return {"status": "inserted", "id": f.id, "score": score}

    except Exception as e:
        print("Task error:", e)
        session.rollback()
        raise
    finally:
        session.close()
