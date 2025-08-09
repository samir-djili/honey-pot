# Container Services (Phase 1)

This directory will contain containerized low/medium interaction honeypot service implementations.

Planned services:
- http-facade: FastAPI app with fake login, admin path, static assets, seeded honey tokens.
- ssh-banner: Async banner + limited auth attempt logger.
- db-handshake: Minimal MySQL/Postgres handshake simulator.
- ftp-banner: Simple control channel banner & command capture (tokenized).

Common design:
- All services emit structured JSON events conforming to `specs/event-schema.json`.
- No execution of uploaded binaries in this tier.
- All run as non-root, read-only filesystem where possible.

Security hardening notes (to implement):
- Distroless or slim base images.
- Drop Linux capabilities.
- Seccomp / AppArmor profiles (see ../../sandbox-policies/).
- Resource limits: CPU shares, memory limit, ulimit (nofile, nproc).
