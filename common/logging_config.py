"""Central structured logging configuration for honeypot services.

Usage:
    from common.logging_config import configure_logging
    configure_logging(service_name="http-facade")
"""
from __future__ import annotations
import logging
import os
import sys
import structlog


def configure_logging(service_name: str) -> None:
    if getattr(configure_logging, "_configured", False):  # idempotent
        return
    log_level = os.environ.get("LOG_LEVEL", "INFO").upper()
    shared_processors = [
        structlog.processors.TimeStamper(fmt="iso", utc=True),
        structlog.processors.add_log_level,
        structlog.processors.StackInfoRenderer(),
        structlog.processors.UnicodeDecoder(),
    ]
    structlog.configure(
        processors=shared_processors
        + [
            structlog.processors.EventRenamer("message"),
            structlog.processors.dict_tracebacks,
            structlog.processors.JSONRenderer(sort_keys=True),
        ],
        wrapper_class=structlog.make_filtering_bound_logger(getattr(logging, log_level, logging.INFO)),
        cache_logger_on_first_use=True,
    )

    logging.basicConfig(
        level=log_level,
        format="%(message)s",
        stream=sys.stdout,
        force=True,
    )
    structlog.get_logger().info("logging_configured", service=service_name, level=log_level)
    configure_logging._configured = True  # type: ignore[attr-defined]
