# VM Profile: Base High-Interaction Sandbox

Purpose: Provide a hardened virtual machine profile suitable for controlled high-interaction honeypot sessions (post-escalation) with strong containment.

## Objectives
- Permit limited attacker interaction (command execution, basic tooling) while preventing lateral movement or outbound misuse.
- Capture enriched telemetry: process tree, network connections, file modifications.
- Enable reproducible forensic snapshots.

## Baseline OS (Candidate)
- Debian Stable minimal OR Ubuntu LTS minimal cloud image.
- Remove unnecessary packages (compilers, dev tools) unless instrumented environment requires.

## Hardening Checklist
- Apply latest security patches pre-deployment.
- Disable password SSH auth; use key + injected fake accounts for deception (keys not granted root).
- Enforce no root login over SSH.
- AppArmor/SELinux enforcing mode.
- Sysctl lockdown (restrict kernel modules loading, disable unprivileged user namespaces if not required).
- Filesystem: Separate /var/log (noexec,nodev), /tmp (noexec,nodev), /home (nodev), read-only root snapshot if feasible.
- Disable cron outbound mail.
- Time sync via internal NTP.

## Network Controls
- Inbound: Only required service ports (e.g., 22, 80) via security group / firewall.
- Outbound: Default DENY. Temporary per-flow allow via controlled proxy if needed for capturing tool behavior (future).
- Logging: All denied egress attempts logged (rate-limited).

## Telemetry Agents (Planned)
- Process monitor (eBPF or auditd baseline) – only whitelist necessary syscalls for logging.
- File integrity watcher (inotify) limited to deception directories.
- Network connection tracer (conntrack polling or eBPF).

## Data Handling
- Local buffer (/var/spool/honeypot) for events if network isolated.
- Periodic flush (signed) to collector.
- Snapshot after session termination triggers artifact export workflow.

## Snapshot Procedure
1. Quiesce telemetry agent writes.
2. Generate manifest (hashes) of collected artifacts (logs, pcaps, command transcripts).
3. Create VM snapshot (hypervisor native or cloud API) – tag with session correlation ID.
4. Export snapshot for offline analysis (if required), then destroy working VM if ephemeral.

## Forensic Artifacts (Planned)
- Command transcript (tokenized + raw where legally permissible, else redacted).
- Process tree JSON.
- Network flow summary (5-tuple + counts + first/last seen timestamps).
- File changes list (path, hash, size, timestamp).

## Deception Elements
- Fake /etc/passwd entries.
- Plausible configuration files with honey credentials.
- Non-sensitive log fragments referencing faux internal hosts.

## Risks & Mitigations
| Risk | Mitigation |
|------|------------|
| Kernel exploit -> escape | Keep host hypervisor patched; use microVM layer (Firecracker) for extra boundary (future). |
| Resource exhaustion (fork bomb) | cgroup limits, process count limits. |
| Data exfil via DNS | Block outbound DNS except resolver stub capturing queries. |

## Status
Documentation draft; implementation pending.
