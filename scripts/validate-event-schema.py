"""Quick validator for sample events against the JSON schema."""
from __future__ import annotations
import json, pathlib, sys
from jsonschema import Draft202012Validator

SCHEMA_PATH = pathlib.Path("specs/event-schema.json")
SCHEMA = json.loads(SCHEMA_PATH.read_text())
validator = Draft202012Validator(SCHEMA)

SAMPLE_EVENT = {
    "event_id": "abcd1234ef567890",
    "timestamp_utc": "2025-01-01T00:00:00Z",
    "sensor_id": "demo",
    "src_ip": "192.0.2.10",
    "src_port": 51123,
    "dst_port": 80,
    "protocol": "http",
    "interaction_level": "low",
    "activity_type": "http_request",
    "outcome": "success",
    "http": {"host": "example", "path": "/", "method": "GET", "status_code": 200, "user_agent_hash": "deadbeefcafebabe"}
}

errors = sorted(validator.iter_errors(SAMPLE_EVENT), key=lambda e: e.path)
if errors:
    for e in errors:
        print("Validation error:", ".".join([str(p) for p in e.path]), e.message)
    sys.exit(1)
print("Sample event valid.")
