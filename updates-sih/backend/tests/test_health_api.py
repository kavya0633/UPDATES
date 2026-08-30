"""
Smoke test for the health endpoint.

Run inside the backend container (or a venv with DATABASE_URL pointed at a
reachable Postgres) with:

    pytest tests/test_health_api.py -v
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from fastapi.testclient import TestClient  # noqa: E402

from app.main import app  # noqa: E402


def test_health_and_root_endpoints():
    """Combined into a single TestClient context: FastAPI's lifespan holds a
    module-level async SQLAlchemy engine, and opening a second, separate
    TestClient context afterwards tries to reuse asyncpg connections against
    a already-closed event loop, raising 'Event loop is closed' on teardown.
    One context covering both assertions avoids that lifecycle conflict."""
    with TestClient(app) as client:
        health_response = client.get("/health")
        assert health_response.status_code == 200
        body = health_response.json()
        assert body["app"] == "UPDATES"
        assert "data_mode" in body

        root_response = client.get("/")
        assert root_response.status_code == 200
        assert root_response.json()["tagline"] == "Real Time. Verified."
