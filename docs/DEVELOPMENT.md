# Development Guide (Phase 1)

## Prerequisites
- Python 3.12
- Docker / Docker Desktop
- PowerShell (Windows) or bash

## Install Dependencies (Local)
```
python -m venv .venv
. .venv/Scripts/Activate.ps1  # Windows PowerShell
pip install --upgrade pip
pip install -r requirements.txt jsonschema
```

## Run HTTP Facade (Local)
```
python -m containers.http-facade.main
```
Browse: http://localhost:8000

## Run SSH Banner (Local)
```
python containers/ssh-banner/server.py
```
Connect: `ssh -p 2222 localhost` (expect banner then disconnect).

## Docker Compose (Phase 1)
```
docker compose -f containers/docker-compose.yml build
docker compose -f containers/docker-compose.yml up
```

## Event Schema Validation
```
python scripts/validate-event-schema.py
```

## Coding Guidelines
- Keep external dependencies minimal.
- Use structured logging (key=value) for all events.
- No raw credential storage.
- Ensure each event includes `event_id`, `timestamp_utc`, `sensor_id`.

## Logging
All services use `common.logging_config.configure_logging(service_name)` producing JSON logs to stdout. Set `LOG_LEVEL=DEBUG` for verbose output.

## Tests
```
pytest -q
```
Add new tests under `tests/`.

## Orchestration
See `deploy/orchestration.md` for future hybrid deployment plans.

## Adding a New Service (Outline)
1. Create directory under `containers/` with service name.
2. Implement minimal protocol interaction (avoid full stack unless needed).
3. Emit events using schema fields.
4. Add Dockerfile and update compose file.
5. Document in `containers/README.md`.

## Security Checklist (Dev)
- Run `pip-audit` before commit.
- No secrets in repo (use .env for local env vars, not committed).
- Prefer read-only root filesystem container (set `read_only: true`).

Status: Living document.
