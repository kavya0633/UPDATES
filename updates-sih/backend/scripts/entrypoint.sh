#!/usr/bin/env bash
set -e

echo "[entrypoint] Waiting for Postgres..."
python - <<'PYEOF'
import time
import sys
import psycopg2
from app.core.config import settings

url = settings.DATABASE_URL_SYNC.replace("postgresql+psycopg2", "postgresql")
for attempt in range(30):
    try:
        conn = psycopg2.connect(url)
        conn.close()
        print("[entrypoint] Postgres is ready.")
        sys.exit(0)
    except Exception as e:
        print(f"[entrypoint] Postgres not ready yet ({e}). Retrying ({attempt+1}/30)...")
        time.sleep(2)
print("[entrypoint] Postgres never became ready.")
sys.exit(1)
PYEOF

if [ "$DATA_MODE" = "mock" ] && [ "$AUTO_SEED" != "false" ]; then
  echo "[entrypoint] DATA_MODE=mock -> checking whether demo data needs seeding..."
  python - <<'PYEOF'
import asyncio
from sqlalchemy import select, func
from app.db.database import AsyncSessionLocal, init_models
from app.db.models import Post

async def check():
    await init_models()
    async with AsyncSessionLocal() as db:
        count = (await db.execute(select(func.count()).select_from(Post))).scalar_one()
        return count

count = asyncio.run(check())
print(f"[entrypoint] Existing post count: {count}")
if count == 0:
    import subprocess
    subprocess.run(["python", "-m", "scripts.seed_demo", "--posts", "24000"], check=True)
else:
    print("[entrypoint] Demo data already present, skipping seed.")
PYEOF
fi

echo "[entrypoint] Starting FastAPI..."
exec uvicorn app.main:app --host 0.0.0.0 --port 8000
