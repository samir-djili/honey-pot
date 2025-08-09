from __future__ import annotations
import os
import multiprocessing
import socket
import time
import asyncio
import httpx

# Ensure deterministic sensor IDs
os.environ.setdefault("SENSOR_ID", "itest-http")

from containers.http_facade.main import app as http_app  # noqa: E402
from containers.ssh-banner.server import main as ssh_main  # noqa: E402
from fastapi.testclient import TestClient


def test_http_and_ssh_basic_workflow():
    # HTTP basic interaction
    client = TestClient(http_app)
    r = client.get("/")
    assert r.status_code == 200

    # Start SSH banner server in subprocess (asyncio loop)
    proc = multiprocessing.Process(target=asyncio.run, args=(ssh_main(),))
    proc.start()
    try:
        _wait_for_port(2222, 5)
        # Connect raw socket to capture banner
        with socket.create_connection(("127.0.0.1", 2222), timeout=3) as s:
            banner = s.recv(128).decode(errors="ignore")
            assert banner.startswith("SSH-2.0-OpenSSH")
    finally:
        proc.terminate()
        proc.join(timeout=2)


def _wait_for_port(port: int, timeout: float):
    start = time.time()
    while time.time() - start < timeout:
        try:
            with socket.create_connection(("127.0.0.1", port), timeout=0.5):
                return
        except OSError:
            time.sleep(0.1)
    raise RuntimeError(f"Port {port} not ready in {timeout}s")
