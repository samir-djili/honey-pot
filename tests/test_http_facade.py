from __future__ import annotations
import os
from fastapi.testclient import TestClient

os.environ.setdefault("SENSOR_ID", "test-http")

from containers.http_facade.main import app  # noqa: E402


def test_root_ok():
    client = TestClient(app)
    r = client.get("/")
    assert r.status_code == 200
    assert "Welcome" in r.text


def test_login_attempt_logs_failure(capfd):
    client = TestClient(app)
    r = client.post("/login", data={"username": "admin", "password": "secret"})
    assert r.status_code == 401
    out, _ = capfd.readouterr()
    assert "auth_attempt" in out
    assert "admin" in out
