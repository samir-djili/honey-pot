from __future__ import annotations
import json
import pathlib
from jsonschema import Draft202012Validator

SCHEMA = json.loads(pathlib.Path("specs/event-schema.json").read_text())
validator = Draft202012Validator(SCHEMA)

def test_sample_valid_event():
    event = {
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
        "http": {"host": "example", "path": "/", "method": "GET", "status_code": 200, "user_agent_hash": "deadbeefcafebabe"},
    }
    errors = list(validator.iter_errors(event))
    assert not errors, "Schema validation errors: " + "; ".join(e.message for e in errors)
