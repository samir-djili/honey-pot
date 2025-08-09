"""Minimal HTTP facade honeypot (Phase 1).
Provides:
- Root endpoint (/)
- Fake login form (/login GET/POST)
- Admin stub (/admin)

Emits structured events (printed to stdout for now) that generally conform to specs/event-schema.json.
No persistence; later phases will send to queue.
"""
from __future__ import annotations
import hashlib
import os
import time
import uuid
from datetime import datetime, timezone
from typing import Any, Dict

from fastapi import FastAPI, Request, Form, Response, status
from fastapi.responses import HTMLResponse, JSONResponse
import structlog
from common.logging_config import configure_logging

SENSOR_ID = os.environ.get("SENSOR_ID", "hp-http-1")

configure_logging("http-facade")
log = structlog.get_logger()
app = FastAPI(title="HTTP Facade Honeypot")


def _now_iso() -> str:
    return datetime.utcnow().replace(tzinfo=timezone.utc).isoformat()


def _hash_ua(ua: str) -> str:
    return hashlib.sha256(ua.encode("utf-8")).hexdigest()[:16]


def build_event(**fields: Any) -> Dict[str, Any]:
    base = {
        "event_id": uuid.uuid4().hex,
        "timestamp_utc": _now_iso(),
        "sensor_id": SENSOR_ID,
        "protocol": "http",
        "interaction_level": "medium",
    }
    base.update(fields)
    return base


@app.middleware("http")
async def record_request(request: Request, call_next):
    start = time.time()
    response: Response = await call_next(request)
    duration = time.time() - start
    ua = request.headers.get("user-agent", "-")
    event = build_event(
        src_ip=request.client.host if request.client else "0.0.0.0",
        src_port=request.client.port if request.client else 0,
        dst_port=request.url.port or (443 if request.url.scheme == "https" else 80),
        activity_type="http_request",
        outcome="success" if response.status_code < 500 else "failure",
        http={
            "host": request.headers.get("host", ""),
            "path": request.url.path,
            "method": request.method,
            "status_code": response.status_code,
            "user_agent_hash": _hash_ua(ua),
        },
        extra={"duration_ms": int(duration * 1000)},
    )
    log.info("event", **event)
    return response


@app.get("/", response_class=HTMLResponse)
async def index():
    return "<html><body><h1>Welcome</h1><p>Please <a href='/login'>login</a>.</p></body></html>"


@app.get("/login", response_class=HTMLResponse)
async def login_form():
    return ("<html><body><h2>Login</h2><form method='post'>"
            "<input name='username'/> <input name='password' type='password'/>"
            "<button type='submit'>Login</button></form></body></html>")


@app.post("/login")
async def login_post(username: str = Form(...), password: str = Form(...)):
    # Always fail (honeypot). Hash password to avoid storing raw.
    _ = hashlib.sha256(password.encode()).hexdigest()  # intentionally not logged raw
    event = build_event(
        src_ip="0.0.0.0",  # filled by middleware already
        dst_port=80,
        activity_type="auth_attempt",
        outcome="failure",
        auth={"username": username, "method": "form", "success": False},
    )
    log.info("event", **event)
    return JSONResponse({"detail": "Invalid credentials"}, status_code=status.HTTP_401_UNAUTHORIZED)


@app.get("/admin", response_class=HTMLResponse)
async def admin_panel():
    # Fake delay to appear realistic
    await _fake_delay()
    return "<html><body><h2>Admin Console</h2><p>Access denied.</p></body></html>"


async def _fake_delay():
    # Introduce jitter
    import random, asyncio
    await asyncio.sleep(random.uniform(0.05, 0.25))


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("containers.http_facade.main:app", host="0.0.0.0", port=8000, log_level="info")
