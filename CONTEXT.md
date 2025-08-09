# Project Context

Comprehensive snapshot of the honey-pot repository state (purpose, architecture, implemented components, gaps, and guiding principles). Keep this updated when major architectural or strategic changes occur.

---
## 1. Purpose
Educational / research honeypot platform emphasizing:
- Breadth of exposed deceptive services (low + medium interaction) for opportunistic attacker telemetry.
- Safety via isolation, immutable containers, and strict egress controls.
- Structured, schema‑validated events suited for enrichment and downstream analytics.
- Progressive escalation path (containers → microVM → full VM) for deeper interactions without increasing baseline risk.

## 2. Current Scope (Phase 1 Early Prototype)
Implemented minimal container services + logging + schema + initial infra skeleton. No persistent event storage yet (stdout only). Escalation / high‑interaction sandbox logic not implemented.

## 3. Interaction Philosophy
| Level | Goal | Example In Repo | Future Expansion |
|-------|------|-----------------|------------------|
| Low | Capture surface probes with minimal state | SSH banner, DB handshake | Telnet, SMB/FTP banners |
| Medium | Retain attacker longer with believable errors / flows | HTTP façade login form | Stateful fake file listings |
| High (Planned) | Deeper behavioral capture in isolated sandbox | (Not yet) | microVM / VM per-session |

## 4. Implemented Services
| Service | Path | Ports (default) | Interaction | Notes |
|---------|------|-----------------|------------|-------|
| HTTP façade (FastAPI) | `containers/http-facade/main.py` | 8000 (host 8080) | Medium | Fake login & request logging |
| SSH banner | `containers/ssh-banner/server.py` | 2222 | Low | Simple banner + single line read |
| DB handshake (MySQL + Postgres) | `containers/db-handshake/server.py` | 3306 / 5432 | Low | Initial handshake + credential sniff |

## 5. Event Model
Defined in `specs/event-schema.json`. Key envelope fields:
- event_id, timestamp_utc, sensor_id
- src_ip, src_port, dst_port
- protocol, interaction_level, activity_type, outcome
- Optional nested facets (auth, http, command, file, enrich)

Planned enhancements:
- HMAC signing of each event (integrity & authenticity)
- Ingest pipeline & persistence tiers (hot/warm/cold)
- IP/token pseudonymization before long-term storage

## 6. Logging & Telemetry
- Unified structured logging via `structlog` configured by `common/logging_config.py`.
- Services emit JSON events adhering (best effort) to schema; currently not enforcing validation at emission.
- No buffering/queue: direct stdout for prototype simplicity.

## 7. Infrastructure Skeleton
| Component | Location | Status |
|-----------|----------|--------|
| Docker Compose (local multi-service) | `containers/docker-compose.yml` | Active |
| Terraform (AWS root) | `deploy/terraform/main.tf` | Skeleton + egress module ref |
| Terraform (Azure / GCP) | `deploy/terraform/azure/`, `gcp/` | Skeleton |
| Egress firewall module | `deploy/terraform/modules/egress_firewall/` | Placeholder provider rules |
| Packer base image | `deploy/packer/honeypot-base.pkr.hcl` | Skeleton |
| Cloud-init high-interaction | `deploy/cloud-init/high-interaction.yaml` | Draft |
| Orchestration strategy doc | `deploy/orchestration.md` | Concept only |

## 8. Security Posture (Prototype)
Implemented:
- Non-root containers (where feasible) & read_only flag in compose.
- Conceptual egress deny (Terraform module scaffolds).
- Structured event boundary (foundation for minimal data principle).

Not Yet Implemented:
- Actual host-level firewall / iptables manifests.
- Seccomp / AppArmor profile artifacts (`sandbox-policies/` placeholders).
- Rate limiting / connection throttling.
- Credential/token hashing pipeline.
- Integrity signing & tamper detection.

## 9. Testing
Current tests (`tests/`):
- HTTP façade endpoints & event pattern basics.
- SSH + HTTP integration concurrency test.
- Event schema sample validation.
- DB handshake handshake path assertions.

Missing tests:
- Negative path & malformed packet handling for DB service.
- Log schema conformance (capture & validate each emitted line).
- Performance / saturation behavior.

## 10. Roadmap Snapshot (Condensed)
Near-Term (Phase 1+):
- Add file / JSONL sink or lightweight queue (Redis Streams / NATS) for events.
- Event builder utility module to avoid duplication & enforce schema pre-validation.
- HMAC signing + secret rotation policy doc.
- Basic seccomp profile examples.
- CI workflow: lint, pytest, pip-audit, terraform validate.

Mid-Term (Phase 2):
- microVM launcher (Firecracker) prototype + escalation triggers.
- Enrichment (GeoIP, ASN) stub + anonymization.
- ClickHouse or OpenSearch ingestion PoC.
- Honey credential generator & detection mapping.

Long-Term (Phase 3+):
- Full VM high-interaction instrumentation (process/file telemetry collection agent integration).
- Adaptive routing engine (scoring + decision rules).
- Artifact sanitation & export pipeline (hash manifest + signing).

## 11. Design Principles (Enforced / Target)
| Principle | Status | Notes |
|-----------|--------|-------|
| Safety by containment | Partial | Egress & profiles pending |
| Observability first | Partial | Events exist; no persistence yet |
| Authenticity gradient | Early | Only small set of protocols |
| Data minimalism | Planned | Pseudonymization not implemented |
| Reproducibility | Partial | Infra skeletons exist, automation lacking |

## 12. Key Gaps / Decisions Pending
| Area | Gap | Decision Needed |
|------|-----|----------------|
| Event persistence | None beyond stdout | Choose interim sink (JSONL vs Redis/NATS) |
| Integrity | No signing | HMAC field & secret mgmt approach |
| Hardening | No seccomp/AppArmor profiles | Generate minimal profiles per service |
| Escalation | No microVM orchestrator | Select toolchain (Firecracker vs Kata) |
| Data privacy | Raw IP & credentials retained transiently | Hashing scheme + salt rotation policy |

## 13. Suggested Next Step Sequence
1. Introduce event builder + schema validation wrapper.
2. Implement JSONL sink with size-based rotation (local dev convenience).
3. Add HMAC signing & verification test.
4. Establish CI pipeline with lint + test + security scan.
5. Add first seccomp profile & update compose to reference it.
6. Prototype microVM run doc (manual) before automating.

## 14. Stakeholder Usage
- Security Researchers: Extend protocol surface & analyze patterns.
- Educators: Demonstrate structured logging & safe deception patterns.
- Contributors: Incrementally add realism while preserving safety controls.

## 15. Updating This Document
Whenever any of: (a) new service type added, (b) escalation architecture changes, (c) persistence mechanism added, (d) security control materially improved. Document update belongs in same PR.

---
Last updated: (set automatically when edited) Replace this line with current date when modifying.
