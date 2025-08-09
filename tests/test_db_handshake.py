import asyncio
import socket
import os
import pytest

# Basic tests for db-handshake service logic (run server in-process)
from containers.db_handshake.server import main, MYSQL_PORT, PG_PORT

@pytest.mark.asyncio
async def test_mysql_handshake_capture(event_loop):
    task = event_loop.create_task(main())
    await asyncio.sleep(0.2)
    try:
        s = socket.create_connection(("127.0.0.1", MYSQL_PORT), timeout=2)
        banner = s.recv(32)
        assert b"5.7.31-hp" in banner
        s.sendall(b"user\x00root\x00pwd")
        await asyncio.sleep(0.2)
        s.close()
    finally:
        task.cancel()
        with pytest.raises(asyncio.CancelledError):
            await task

@pytest.mark.asyncio
async def test_pg_handshake_capture(event_loop):
    task = event_loop.create_task(main())
    await asyncio.sleep(0.2)
    try:
        s = socket.create_connection(("127.0.0.1", PG_PORT), timeout=2)
        s.sendall(b"\x00\x00\x00\x08\x04\xd2\x16/" )
        # read auth request
        resp = s.recv(16)
        assert resp.startswith(b"R")
        s.close()
    finally:
        task.cancel()
        with pytest.raises(asyncio.CancelledError):
            await task
