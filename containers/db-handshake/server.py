"""Minimal DB handshake honeypot for MySQL & Postgres protocols (very low interaction).
- Listens on two ports (default 3306 for MySQL, 5432 for Postgres) unless overridden by env vars.
- Sends an initial version/banner packet then records any initial bytes from client as login attempt.
- Does NOT implement full protocol state machine; aims for safe early credential capture only.
"""
from __future__ import annotations
import asyncio
import os
import uuid
from datetime import datetime, timezone
import structlog
from common.logging_config import configure_logging

SENSOR_ID = os.environ.get("SENSOR_ID", "hp-db-1")
MYSQL_PORT = int(os.environ.get("HP_MYSQL_PORT", "3306"))
PG_PORT = int(os.environ.get("HP_PG_PORT", "5432"))

configure_logging("db-handshake")
log = structlog.get_logger()


def now_iso():
    return datetime.utcnow().replace(tzinfo=timezone.utc).isoformat()


def event(**fields):
    base = {
        "event_id": uuid.uuid4().hex,
        "timestamp_utc": now_iso(),
        "sensor_id": SENSOR_ID,
        "protocol": "db",
        "interaction_level": "low",
    }
    base.update(fields)
    return base


async def mysql_handler(reader: asyncio.StreamReader, writer: asyncio.StreamWriter):
    addr = writer.get_extra_info("peername")
    ip, port = addr[0], addr[1]
    # Simplified MySQL initial handshake (not spec-complete)
    banner = b"\x0a5.7.31-hp\x00"  # protocol version + server version string
    writer.write(banner)
    await writer.drain()
    log.info("event", **event(src_ip=ip, src_port=port, dst_port=MYSQL_PORT, activity_type="connection_start", outcome="success"))
    try:
        data = await asyncio.wait_for(reader.read(128), timeout=4)
        if data:
            log.info(
                "event",
                **event(
                    src_ip=ip,
                    src_port=port,
                    dst_port=MYSQL_PORT,
                    activity_type="auth_attempt",
                    outcome="failure",
                    auth={"username": _extract_printable(data)[:32], "method": "mysql-handshake", "success": False},
                ),
            )
    except asyncio.TimeoutError:
        pass
    finally:
        writer.close()
        await writer.wait_closed()
        log.info("event", **event(src_ip=ip, src_port=port, dst_port=MYSQL_PORT, activity_type="connection_end", outcome="success"))


async def pg_handler(reader: asyncio.StreamReader, writer: asyncio.StreamWriter):
    addr = writer.get_extra_info("peername")
    ip, port = addr[0], addr[1]
    # Postgres sends no banner until client startup message; we fake an Authentication request after reading.
    log.info("event", **event(src_ip=ip, src_port=port, dst_port=PG_PORT, activity_type="connection_start", outcome="success"))
    try:
        data = await asyncio.wait_for(reader.read(256), timeout=4)
        if data:
            # Send minimal Authentication request (not spec-complete)
            writer.write(b"R\x00\x00\x00\x08\x00\x00\x00\x05")  # Authentication MD5 (fake)
            await writer.drain()
            log.info(
                "event",
                **event(
                    src_ip=ip,
                    src_port=port,
                    dst_port=PG_PORT,
                    activity_type="auth_attempt",
                    outcome="failure",
                    auth={"username": _extract_printable(data)[:32], "method": "pg-startup", "success": False},
                ),
            )
    except asyncio.TimeoutError:
        pass
    finally:
        writer.close()
        await writer.wait_closed()
        log.info("event", **event(src_ip=ip, src_port=port, dst_port=PG_PORT, activity_type="connection_end", outcome="success"))


def _extract_printable(data: bytes) -> str:
    return ''.join(chr(b) if 32 <= b < 127 else '.' for b in data)


async def main():
    mysql_server = await asyncio.start_server(mysql_handler, "0.0.0.0", MYSQL_PORT)
    pg_server = await asyncio.start_server(pg_handler, "0.0.0.0", PG_PORT)
    log.info("db_listening", mysql_port=MYSQL_PORT, pg_port=PG_PORT)
    async with mysql_server, pg_server:
        await asyncio.gather(mysql_server.serve_forever(), pg_server.serve_forever())


if __name__ == "__main__":
    asyncio.run(main())
