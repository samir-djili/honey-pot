# Isolation Profile: Standalone Sensor Node

Objective: Blueprint for a single-purpose honeypot sensor running one or a narrow set of deceptive services, physically or virtually isolated from analysis backend.

## Use Cases
- Edge network placement (branch office, remote site).
- Diversity of IP space exposure.
- High-risk environments needing strong segregation.

## Architecture
- Service process (container or bare) -> local event spool -> signed batch export -> central collector (one-way).

## Controls
| Control | Implementation |
|---------|----------------|
| Egress | nftables: drop all except collector IP:port (optional) |
| Integrity | HMAC per event + daily rotating key (stored encrypted) |
| Time Sync | Local NTP server or GPS if offline fallback |
| Updates | Periodic signed image refresh (immutable rootfs) |

## Event Export
1. Buffer events in JSONL rotated hourly.
2. At interval, generate manifest with SHA256 hashes.
3. Sign manifest (detached signature) with node key.
4. Send manifest + batch via secure channel (HTTPS POST or scp pull model from collector) – collector initiates only if design allows.

## Deception Material
- Hostname suggests peripheral system (e.g., br-edge-cache01).
- Logs referencing internal faux hosts (non-routable) to encourage scanning.

## Monitoring
- Heartbeat event every 5 minutes (type=heartbeat).
- Alert if 2 consecutive heartbeats missed.

Status: Draft.
