# PayloadSecure – Dark Web Monitoring Platform (Self-Hosted)

Internal multi-tenant Dark Web Monitoring (DWM) system operated by PayloadSecure for managed clients.  
Runs fully on Kali Linux using Docker Compose (FastAPI + Celery + Redis + Postgres + OpenSearch + Tor).

---

## 1. Prerequisites (Kali)

```bash
sudo apt update
sudo apt install -y docker.io docker-compose tor git
sudo systemctl enable docker --now

2. Project Root
cd ~/darkweb-monitoring-system

3. Copy and configure environment
cp .env.example .env
nano .env


Fill at minimum:

ADMIN_API_KEY

DATABASE_URL (already provided internally)

Temporary SMTP placeholders are fine

Leave Telegram disabled for now (TELEGRAM_ENABLED=false)

4. Build and start the stack
docker compose up --build


First launch may take ~1–2 minutes.

You should see:

postgres

redis

opensearch

web (FastAPI)

worker

torproxy

All running.

5. Apply database migrations

Open new terminal:

docker compose exec web alembic upgrade head

6. Validate API is responding
curl http://localhost:8000/health


Expected:

{"status": "ok"}

7. Register a client (tenant)
curl -X POST http://localhost:8000/admin/clients \
  -H "x-admin-key: SUPERSECRET" \
  -H "Content-Type: application/json" \
  -d '{"name": "Acme Corp", "client_id": "acme"}'

8. Trigger a scan manually
curl -X POST http://localhost:8000/admin/scan \
  -H "x-admin-key: SUPERSECRET" \
  -H "Content-Type: application/json" \
  -d '{"client_id": "acme"}'

9. List findings
curl -X GET "http://localhost:8000/admin/findings?client_id=acme" \
  -H "x-admin-key: SUPERSECRET"

10. Mark as Valid or False Positive (analyst triage)
curl -X POST http://localhost:8000/admin/findings/triage \
  -H "x-admin-key: SUPERSECRET" \
  -H "Content-Type: application/json" \
  -d '{"finding_id": 1, "status": "valid"}'

11. Generate & (optional) email PDF report
curl -X POST http://localhost:8000/admin/report \
  -H "x-admin-key: SUPERSECRET" \
  -H "Content-Type: application/json" \
  -d '{"client_id": "acme"}'


Reports are saved locally; SMTP can later be enabled for auto-delivery.

Rotate Tor Circuit
docker compose exec torproxy /rotate-tor.sh


If you want to call from host:

docker compose exec torproxy /rotate-tor.sh

Backup & Restore Postgres

Backup:

docker compose exec postgres pg_dump -U dwmapp dwmdb > backup.sql


Restore:

cat backup.sql | docker compose exec -T postgres psql -U dwmapp dwmdb

Logs
docker compose logs -f web
docker compose logs -f worker
docker compose logs -f torproxy

Security Hardening (later)

✅ Put behind VPN
✅ Use nginx reverse proxy with HTTPS
✅ Rotate ADMIN_API_KEY periodically
✅ Enable SMTP with secure provider
✅ Enable Telegram collector (optional)

Next Steps After Base Setup

Configure a real SMTP (Gmail / Outlook / ProtonMail)

Enable Telegram collector

Add more paste/gist collectors

Move from Kali → VPS/cloud (if desired)


---

## ✅ Next for you now

Once you paste this `README.md`:

### ✅ Then you run:

```bash
docker compose up --build


And after containers are up:

docker compose exec web alembic upgrade head
