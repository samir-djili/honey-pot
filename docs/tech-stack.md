# Tech Stack Decision

This document captures rationale for selected technologies for implementing the honeypot platform.

## Guiding Principles
- Safety first (isolation, least privilege, observability).
- Maintainability & readability over micro-optimizations.
- Leverage mature, widely adopted open-source components.
- Clear upgrade path and version pinning.

## Languages
| Layer | Language | Rationale |
|-------|----------|-----------|
| Container façade services | Python 3.12 | Fast iteration, rich async ecosystem (asyncio), mature HTTP libs, paramiko for SSH simulation, easy packaging |
| Event normalization | Python | Reuse common models + Pydantic for schema enforcement |
| High-interaction agents | Go (planned) | Static binaries, low runtime overhead, good concurrency for syscall/event streaming |
| Utility scripts | Python / PowerShell (Windows) | Admin & automation portability |

## Frameworks / Libraries (Initial)
| Purpose | Choice | Notes |
|---------|--------|-------|
| HTTP façade | FastAPI | Async, OpenAPI generation, easy dependency injection |
| SSH banner & limited auth | AsyncSSH or custom asyncio socket | Lightweight handshake control |
| Messaging / queue | NATS or Redis Streams (phase 1) | Simple deployment; later Kafka optional for scale |
| Schema validation | Pydantic v2 | Performance & type hints |
| Logging | structlog + standard logging | JSON structured output |
| Container runtime hardening | distroless / slim base + Docker buildkit | Reduce attack surface |
| Telemetry export | JSON over UDP + optional HTTPS POST | Simplicity first |
| Egress filtering (host) | nftables / iptables scripts | Deny by default |

## Storage (Progressive)
| Phase | Hot Store | Warm Store | Cold Store |
|-------|----------|-----------|-----------|
| 1 | Local JSONL files | N/A | Compressed archives |
| 2 | OpenSearch / Elasticsearch | S3-compatible object store (aggregated parquet) | Object store glacier tier |
| 3 | ClickHouse (metrics) | Same | Same |

## Observability
- Metrics: Prometheus + node_exporter (non-sensitive metrics only) (Phase 2).
- Dashboards: Grafana (Phase 2).
- Tracing: OpenTelemetry (later, for internal dev debugging only).

## Deployment / IaC
- Compose / simple scripts (Phase 1) -> Terraform + Ansible (Phase 2+) -> GitOps pattern (Phase 3).

## Security Tooling
- Dependency scanning: pip-audit.
- Container scanning: Trivy.
- Secrets scanning: gitleaks in CI.

## Runtimes
- Containers: Docker / containerd.
- microVM: Firecracker (exploration Phase 2+).
- VM: KVM/QEMU or cloud provider-managed (e.g., EC2) with hardened baseline.

## Version Pinning Strategy
- Use `requirements.txt` with explicit versions.
- Renovate or Dependabot later for controlled updates.

## Alternatives Considered
| Need | Alternative | Reason Deferred |
|------|------------|-----------------|
| HTTP service | Go Fiber | Less developer familiarity initially |
| Queue | Kafka | Overhead for early phase |
| Storage | TimescaleDB | Focus on document + columnar separation first |
| Full SSH emulation | Cowrie | Strong project but custom minimal control for pedagogy |

## Risks
- Python async misconfiguration causing blocking -> Mitigation: profiling & linting.
- Over-collection of data -> Mitigation: privacy review per new field.

## Next Steps
1. Define event schema (specs/event-schema.json).
2. Implement minimal HTTP façade (no real secrets) + structured logging.
3. Add SSH banner stub.
4. Add local file-based event collector.
