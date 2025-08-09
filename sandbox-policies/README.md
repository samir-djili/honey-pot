# Sandbox Policies

This directory will describe mandatory and optional sandboxing hardening artifacts for both container and VM tiers.

Planned documents:
- seccomp-http.json (profile concept) – restrict syscalls for HTTP façade.
- seccomp-ssh.json – restrict to networking, read operations needed for banner.
- apparmor-http.profile – limit file access to read-only assets.
- nftables-egress.rules – deny all except collector IP/port.
- resource-limits.md – recommended ulimit and cgroup settings per service.

Goals:
- Provide auditable, version-controlled description of isolation boundaries.
- Ensure reproducibility across environments.
