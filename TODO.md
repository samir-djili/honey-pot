# TODO / Work Board
Master actionable backlog (living list). Use checkboxes for quick status. Grouped by stage.

Legend: 
- [ ] Not started
- [~] In progress / partial
- [x] Done
- [!] Blocked / decision required

## 1. Core Services & Protocol Surface
- [x] HTTP façade (basic routes + fake login)
- [x] SSH banner low-interaction server
- [x] DB handshake (MySQL/Postgres)
- [ ] Telnet banner service
- [ ] SMB/FTP minimal banner stubs
- [ ] HTTPS support (self-signed cert generation script)
- [ ] Configurable banner rotation framework

## 2. Event & Telemetry Pipeline
- [x] JSON Schema definition (`specs/event-schema.json`)
- [ ] Central event builder utility (DRY across services)
- [ ] Inline schema validation at emit time (toggle via env)
- [ ] Event HMAC signing (integrity)
- [ ] Local JSONL/file sink (rotation)
- [ ] Queue prototype (NATS or Redis Streams) behind feature flag
- [ ] Enrichment stub (GeoIP/ASN) with pseudonymization
- [ ] Event severity scoring heuristic

## 3. Persistence & Storage
- [ ] Hot store prototype (e.g., SQLite/JSONL for dev) 
- [ ] Evaluate ClickHouse vs OpenSearch for warm analytics
- [ ] Cold archive (object storage layout spec)

## 4. Security & Hardening
- [ ] Seccomp profiles for each container
- [ ] AppArmor profile examples
- [ ] Drop unneeded Linux capabilities in compose
- [ ] Rate limiting / connection throttling (per service)
- [ ] Outbound egress enforcement scripts / iptables config
- [ ] Credential hashing / tokenization pipeline
- [ ] Honey credential generator + rotation script
- [ ] Supply chain: pin base image digests
- [ ] pip-audit in CI

## 5. Escalation & Isolation
- [ ] microVM (Firecracker) manual launch doc -> automation
- [ ] Escalation trigger rules engine (threshold + signatures)
- [ ] Session routing mechanism (reverse proxy or sidecar)
- [ ] VM snapshot & artifact export workflow
- [ ] Disposable sensor rotation automation script

## 6. Infrastructure as Code / Deployment
- [~] Terraform AWS skeleton (egress module integrated) (enhance variables & outputs)
- [ ] Terraform Azure fleshed out (networking, egress rules)
- [ ] Terraform GCP fleshed out
- [ ] Module tests / validation in CI
- [ ] Packer build pipeline automation
- [ ] Cloud-init refinement (instrumentation agents)
- [ ] Topology diagram (Mermaid) in docs

## 7. Testing & Quality
- [x] Unit tests for existing services
- [ ] Capture logs & assert JSON schema per event line
- [ ] Negative tests (malformed packets, timeouts)
- [ ] Load test scripts (locust or custom) for saturation behavior
- [ ] Fuzz basic protocol parsers (where applicable)
- [ ] Integration test incl. db-handshake service
- [ ] Performance baseline metrics doc

## 8. CI/CD
- [ ] GitHub Actions workflow: lint (ruff / flake8), pytest, coverage
- [ ] Security scanning: pip-audit, Trivy (images)
- [ ] Terraform fmt & validate step
- [ ] Build & push dev images on main branch
- [ ] Release tagging & changelog automation

## 9. Documentation
- [x] README baseline (updated for services)
- [x] CONTEXT overview document
- [ ] Data dictionary (field definitions & types)
- [ ] Architecture diagrams (ASCII + Mermaid)
- [ ] Escalation decision matrix doc (expanded, operational)
- [ ] Privacy & data handling policy doc
- [ ] Contributor guidelines update (post-code stage)

## 10. Observability & Metrics
- [ ] Heartbeat event emission per service
- [ ] Basic metrics endpoint (/metrics) for HTTP façade (Prometheus)
- [ ] Centralized correlation ID propagation improvement
- [ ] Alerting rule examples (docs)

## 11. Tooling & Developer Experience
- [ ] Makefile / task runner (common actions)
- [ ] Pre-commit hooks (lint, schema check)
- [ ] Local dev compose profile (selective services)
- [ ] Script: generate self-signed certs
- [ ] Interactive banner/version mutator tool

## 12. Future / Stretch
- [ ] Adaptive ML-based routing scorer
- [ ] Threat intel feed integration (STIX / MISP)
- [ ] ICS/OT protocol mock (high caution)
- [ ] Container image attestations (cosign)
- [ ] TPM attestation proof-of-concept

## 13. Decision Log (to extract to DECISIONS.md later)
- Chose Python for rapid protocol stubs (future Go agents possible).
- Structured events via structlog + JSON Schema for consistency.
- Multi-cloud terraform skeletons early to avoid cloud lock-in.
- Low interaction first to minimize risk while building safety scaffolding.

## 14. Recently Completed (Keep Trimmed)
- Added db-handshake service (MySQL & Postgres minimal)
- Updated README project status
- Added integration tests (HTTP + SSH)
- Added egress firewall Terraform module skeleton

---
Add new items above existing groups when possible; prune or archive done tasks periodically.
