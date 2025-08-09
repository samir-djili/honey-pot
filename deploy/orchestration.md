# Orchestration Strategy (Planned)

## Goals
- Declarative deployment for container + VM + microVM hybrid honeypot.
- Reproducible environments across lab, staging, and Internet-exposed sensors.
- Safe escalation workflow (container -> microVM/VM) codified.
- Multi-cloud optionality (AWS, Azure, GCP minimal skeletons) to diversify IP space.

## Phased Tooling
| Phase | Container Layer | VM Layer | microVM Layer | Infra as Code |
|-------|-----------------|---------|---------------|---------------|
| 1 | Docker Compose | Manual cloud / KVM docs | N/A | Documentation |
| 2 | Compose + Make targets | Terraform (VM provisioning) | Firecracker scripts | Terraform + Ansible |
| 3 | Lightweight orchestrator (Nomad / k8s minimal) | Terraform modules | Firecracker API daemon | GitOps (ArgoCD / Flux) |

## Cloud Variants
- AWS: `deploy/terraform/main.tf` (base skeleton)
- Azure: `deploy/terraform/azure/main.tf`
- GCP: `deploy/terraform/gcp/main.tf`

## Escalation Flow (Conceptual)
1. Container sensor emits event scoring above threshold (e.g., exploit signature).
2. Orchestrator posts job to microVM launcher service (Firecracker API wrapper).
3. microVM started with correlation ID; network policy applied (egress deny).
4. Session traffic sticky-routed (reverse proxy or L4 rules) to microVM.
5. On session end / timeout, microVM emits final telemetry, snapshot manifest created, microVM destroyed.

## Components (Future)
- escalation-controller: Listens to event bus, applies routing policy.
- microvm-launcher: Manages Firecracker instances lifecycle.
- vm-provisioner: Terraform wrapper for high-interaction long-lived VM pools.
- collector: Receives signed events; persists & enriches.

## State & Configuration
- Git repository stores service + policy definitions.
- Sensitive secrets (signing keys) kept in external secret manager (e.g., HashiCorp Vault) not in repo.

## Rollback Strategy
- Versioned Terraform state with remote backend.
- Container images immutable (tag by git SHA); roll back via previous tag.
- microVM rootfs snapshots versioned; retain last N.

## Security Controls
- Deployment pipelines run security scans (pip-audit, Trivy) before publish.
- Signed container images (cosign) (Phase 3).

## Open Questions
- Selection criteria for when to escalate HTTP vs SSH sessions.
- Automated teardown grace period tuning.

Status: Draft.
