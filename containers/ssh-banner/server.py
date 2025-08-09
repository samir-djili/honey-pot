"""Minimal SSH banner & auth attempt logger.
This is NOT a full SSH implementation; it only presents a banner and parses simple user/password style attempts.
Later phases may replace with AsyncSSH limited server mode.
"""
from __future__ import annotations
import asyncio
import os
import uuid
from datetime import datetime, timezone
import structlog
from common.logging_config import configure_logging

SENSOR_ID = os.environ.get("SENSOR_ID", "hp-ssh-1")
BANNER_VARIANTS = [
    "SSH-2.0-OpenSSH_8.6p1",
    "SSH-2.0-OpenSSH_8.4p1 Ubuntu-6",
    "SSH-2.0-OpenSSH_7.9p1 Debian-10",
]

configure_logging("ssh-banner")
log = structlog.get_logger()


def now_iso():
    return datetime.utcnow().replace(tzinfo=timezone.utc).isoformat()


def event(**fields):
    base = {
        "event_id": uuid.uuid4().hex,
        "timestamp_utc": now_iso(),
        "sensor_id": SENSOR_ID,
        "protocol": "ssh",
        "interaction_level": "low",
    }
    base.update(fields)
    return base


async def handle_client(reader: asyncio.StreamReader, writer: asyncio.StreamWriter):
    addr = writer.get_extra_info("peername")
    ip, port = addr[0], addr[1]
    import random
    banner = random.choice(BANNER_VARIANTS)
    writer.write((banner + "\r\n").encode())
    await writer.drain()
    log.info("event", **event(src_ip=ip, src_port=port, dst_port=22, activity_type="connection_start", outcome="success"))

    try:
        data = await asyncio.wait_for(reader.readline(), timeout=5)
        if data:
            line = data.decode(errors="ignore").strip()[:128]
            # naive parse: expecting something like 'user root password test'
            parts = line.split()
            username = parts[1] if len(parts) > 1 else "?"
            log.info(
                "event",
                **event(
                    src_ip=ip,
                    src_port=port,
                    dst_port=22,
                    activity_type="auth_attempt",
                    outcome="failure",
                    auth={"username": username, "method": "simple", "success": False},
                ),
            )
    except asyncio.TimeoutError:
        pass
    finally:
        log.info("event", **event(src_ip=ip, src_port=port, dst_port=22, activity_type="connection_end", outcome="success"))
        writer.close()
        await writer.wait_closed()


async def main():
    server = await asyncio.start_server(handle_client, "0.0.0.0", 2222)
    addr = ", ".join(str(s.getsockname()) for s in server.sockets)
    log.info("ssh_banner_listening", address=addr)
    async with server:
        await server.serve_forever()


if __name__ == "__main__":
    asyncio.run(main())
