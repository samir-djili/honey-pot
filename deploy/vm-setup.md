# VM Setup Guide (High-Interaction Sandbox)

Status: Draft (no automation executed yet). Provides baseline manual + IaC skeleton for VM honeypot nodes.

## Objectives
- Strong isolation boundary (own kernel) for high-interaction sessions.
- Minimal attack surface; instrumentation ready.
- Deterministic build using image templating (Packer) + provisioning.

## Option A: Manual Quick Start (Lab)
1. Provision minimal VM (Debian / Ubuntu LTS) with 1 vCPU, 1GB RAM, 20GB disk.
2. Update & patch:
   ```
   sudo apt update && sudo apt -y full-upgrade
   ```
3. Create honeypot user:
   ```
   sudo useradd -m -s /bin/bash hpuser
   sudo passwd -l root
   ```
4. Hardening (sample):
   - Disable password SSH auth: set `PasswordAuthentication no` in `/etc/ssh/sshd_config`.
   - Add fake accounts (locked) for deception (`useradd -M -s /usr/sbin/nologin dbbackup`).
   - Apply minimal firewall: `ufw default deny outgoing; ufw allow 22/tcp; ufw enable` (adjust for allowed services).
5. Install telemetry agents placeholder (future): `sudo mkdir -p /opt/honeypot/agent`.
6. Configure journald persistent + rate limits.
7. Reboot and snapshot (hypervisor or cloud snapshot) -> label `hp-base-v1`.

## Option B: Cloud-Init Based
Provide a cloud-init user-data file that can be passed at instance launch.
See `deploy/cloud-init/high-interaction.yaml`.

## Option C: Image Pipeline (Recommended)
Use Packer to bake a base image with hardened baseline + version tag.

```
packer build packer/honeypot-base.pkr.hcl
```

Then Terraform provisions N instances referencing that image.

## Network Segmentation
- Place VM in isolated subnet (no route to prod). Only required inbound ports opened via security group.
- Outbound blocked except DNS (optional capture) and event collector endpoint.

## Egress Firewall (Example nftables rules excerpt)
```
#!/usr/sbin/nft -f
flush ruleset

add table inet filter
add chain inet filter output { type filter hook output priority 0; policy drop; }
add rule inet filter output ip daddr $COLLECTOR_IP tcp dport $COLLECTOR_PORT accept
add rule inet filter output ct state established,related accept
add rule inet filter output meta l4proto icmp accept
```

## Telemetry Event Forwarding (Planned)
- Local agent writes JSON events to `/var/spool/hp-events/`. A forwarder signs + batches to collector over HTTPS (one-way).

## Escalation Integration
- Instances tagged with role=hp-high; orchestration layer assigns sticky sessions via reverse proxy rule.

## Forensic Snapshot Procedure
1. Quiesce agent writes (`systemctl stop hp-agent`).
2. Generate manifest of artifacts `sha256sum /var/spool/hp-events/* > /tmp/manifest.txt`.
3. Snapshot disk (cloud API / hypervisor) named `hp-session-<session_id>`.
4. Restart agent or destroy VM if ephemeral model.

## Deception Layout
```
/home/hpuser/
  logs/           # Faux service logs (rotated)
  configs/        # Non-sensitive config templates with honey creds
  scripts/        # Harmless maintenance scripts referencing fake hosts
```

## Cloud-Init Data Dictionary
| Key | Purpose |
|-----|---------|
| users | Define hpuser + locked fake users |
| write_files | Seed deception artifacts |
| runcmd | Apply firewall & hardening steps |

## Open Items
- Add eBPF agent spec.
- Define signing key distribution model.

