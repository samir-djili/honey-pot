<div align="center">

# Honey Pot Project (Educational / Research)

Strategic deception & telemetry framework for observing opportunistic attackers safely.

</div>

## ⚠️ Legal / Ethical Notice
This repository is for defensive security education, research, and threat intelligence enrichment. Operate ONLY against infrastructure you own or have explicit written permission to use. Do not entice, engage, retain, or monetize attacker data in ways that could violate privacy, wiretap, data protection, or computer misuse laws in your jurisdiction. Always consult legal counsel before Internet exposure.

## 1. Purpose & Scope
Design and document a realistic, maintainable honeypot platform that:
* Attracts common automated and semi‑manual attacks (scanners, brute force, basic exploitation kits).
* Captures high‑fidelity telemetry (network, protocol, interaction, timing, intent pivots) with minimal risk.
* Supplies structured data for downstream analysis, alerting, and enrichment (SIEM, ML pipelines, CTI feeds).
* Demonstrates layered deception (surface, interaction depth, and planted artifacts) without enabling harm.

Focus: breadth of emulated services over deep full‑stack emulation at initial phase (low/medium interaction). Future roadmap may include controlled high‑interaction sandboxes with containment controls.

## 2. Threat & Actor Model (Initial)
| Dimension | In Scope | Out of Scope (Phase 1) |
|-----------|----------|------------------------|
| Actors | Opportunistic scanners, basic credential stuffers, commodity bots, script kiddies | Nation-state long-haul, supply-chain compromise |
| Intent | Enumeration, brute force, commodity exploit deployment | Targeted lateral movement post‑exploit |
| Techniques | Common service scans (Nmap, masscan), weak credential attempts (SSH/RDP/HTTP Basic), generic RCE payload drop attempts | Zero-days, kernel rootkits, advanced evasion |
| Impact Concern | Abuse of honeypot infra for outbound attacks | Full pivot into prod network |

## 3. Interaction Levels
* Low Interaction: Protocol banners & minimal handshake responses (safe, scalable, limited behavioral depth).
* Medium Interaction: State tracking per session, plausible error codes, timing jitter, synthetic filesystem stubs.
* Planned High Interaction (Phase ≥3): Container/VM sandbox with strict egress reduction + dynamic instrumentation.

## 4. Core Design Pillars
1. Safety by Containment: Network egress restriction, resource quotas, immutable base images.
2. Observability First: Unified event envelope + correlation IDs across layers.
3. Authenticity Gradient: Enough realism to retain sessions without replicating full production stacks.
4. Data Minimalism: Collect only data necessary for security goals; scrub inadvertent PII.
5. Reproducibility: Infrastructure-as-metadata (docs + manifests) enabling deterministic rebuilds (actual code not yet here).

## 5. Planned (Future) Repository Structure (No Code Yet)
```
docs/                # Extended design, playbooks, schema references
specs/               # Formal data schemas (OpenAPI / JSON Schema)
threat-intel/        # Normalization & enrichment reference docs
deploy/              # IaC templates (placeholders) & topology diagrams
dashboards/          # Example queries & visualization definitions
datasets/            # Sanitized sample event JSON (artificial)
scripts/             # Utility placeholders (non-executable stubs initially)
containers/          # Container service definitions (non-executable stubs initially)
vm-profiles/         # High-interaction VM build docs (packer/cloud-init specs - doc only now)
sandbox-policies/    # AppArmor/seccomp profiles, egress ACL descriptions (text)
microvm/             # Notes on Firecracker/Kata/gVisor usage & constraints
isolation-profiles/  # Patterns for fully isolated / standalone sensor deployments (docs only)
```

### 5a. Deployment Modes Overview
Three supported deployment archetypes. Choose based on interaction depth, operational overhead tolerance, and isolation requirements.

| Mode | Description | Strengths | Limitations | When To Use | Relative Complexity |
|------|-------------|-----------|------------|-------------|---------------------|
| Docker-Only | All honeypot services as low/medium interaction containers on hardened host | Fast iteration, high density, easy rotation, low cost | Shared kernel risk, not safe for untrusted binary execution, limited deep forensics | Early phases, broad surface coverage, lightweight external PoC | Low |
| VM-Only | Each honeypot (or small group) runs in its own VM (cloud or on-prem) | Strong isolation, full OS telemetry, safer for high-interaction | Higher resource cost, slower scale-out, more patching overhead | When deep post-exploit interaction is primary goal or strict isolation mandated | Medium-High |
| Hybrid (Docker + VM/microVM) | Containers provide breadth; selective escalation to VM/microVM for depth | Optimized cost vs depth, scalable, controlled risk for high-interaction | More orchestration complexity, routing logic required | Mature deployments seeking both scale & rich intelligence | High |

Decision Flow (Simplified):
```
Need malware execution / full process telemetry? -> VM / Hybrid
Else if resource budget tight & focus on scanning/credential abuse? -> Docker-Only
Else -> Hybrid for future-proofing
```

Repository Mapping (Conceptual):
| Directory | Docker-Only | VM-Only | Hybrid |
|-----------|------------|---------|--------|
| containers/ | Primary service definitions | Optional (may hold tooling helpers) | Breadth layer |
| vm-profiles/ | Optional (future) | Core | Depth layer |
| microvm/ | Optional | Optional | Escalation mid-layer |
| sandbox-policies/ | Container hardening focus | VM hardening focus (AppArmor/SELinux docs) | Both |
| isolation-profiles/ | Edge node rotation patterns | Dedicated sensor variants | Air-gap + disposable escalation |

Operational Highlights:
* Docker-Only: Emphasize banner realism, timing jitter, broad protocol coverage, strict egress block.
* VM-Only: Emphasize OS hardening baseline, snapshot cadence, fine-grained process/file telemetry mapping.
* Hybrid: Implement container event scoring; trigger VM/microVM allocation on threshold; unify event IDs across tiers.

Migration Path Examples:
1. Start Docker-Only -> Add one VM for SSH high-interaction -> Evolve to Hybrid.
2. Start VM-Only (small lab) -> Introduce containers to expand protocol diversity without large cost increase.

Key Metrics Per Mode:
| Metric | Docker-Only Target | VM-Only Target | Hybrid Target |
|--------|--------------------|----------------|---------------|
| Avg. cost / exposed service | Lowest | Highest | Mid | 
| Session depth score (relative) | Low-Med | High | Adaptive |
| Mean deployment time | Minutes | Tens of minutes | Mixed |
| Isolation strength | Moderate (hardened) | High | High (conditional) |

Security Caveat: Do not run attacker-executed code in Docker-Only mode; escalate first.

### 5b. Hybrid Runtime Architecture (Containers + VMs)
Objective: Leverage lightweight containers for scalable low/medium interaction while reserving isolated VMs (or microVMs) for controlled high-interaction capture.

Layers:
1. Edge Exposure (Container Tier)
	* Services: SSH banner, HTTP façade, DB handshakes, SMB/FTP minimal.
	* Traits: Fast rotation (image rebuilds / banner variants), low resource footprint.
	* Hardening (conceptual):
	  - Read-only root FS, non-root user.
	  - Drop Linux capabilities (retain only NET_BIND_SERVICE where needed or use auth proxy).
	  - Seccomp + AppArmor/SELinux profiles (see `sandbox-policies/`).
	  - User namespaces + memory/cpu quotas.
2. Mediation / Telemetry Bus
	* Message queue or append-only event forwarder (container) on a management subnet.
	* One-way trust: Sensors sign events (HMAC) -> collector verifies -> stores.
3. High-Interaction Zone (VM / microVM Tier)
	* Triggered escalation: When attacker reaches certain interaction threshold (e.g., multi-stage auth attempt, exploitation signature) traffic can be sticky-routed to a high-interaction instance.
	* VM Profiles: Minimal OS, instrumented (syscall, process spawn, network), aggressive egress DENY.
	* Snapshot Strategy: Pre-exposure golden image; periodic diff snapshots (copy-on-write) for forensic export.
4. Analysis / Storage Plane (Out-of-Band)
	* Receives only sanitized, schema-conformant events.
	* No inbound path from storage back to traps.

Networking Segmentation (conceptual):
```
Internet
  |
  |--> Edge VLAN (Containers) --(one-way events)--> Telemetry VLAN --> Storage / Analysis
  |             \
  |              > Conditional Route --> Sandbox VLAN (VM/microVM)
```

Traffic Steering Options (document stage only):
* Sticky token (cookie/session id) triggers re-proxy to VM backend.
* Reverse proxy rule matching exploit attempt pattern routes to deeper sandbox.
* Time-delay + banner variation to reduce fingerprint correlation.

microVM Consideration:
* Firecracker/Kata: Middle ground when full VM is heavy; used for short-lived deep sessions (auto-destroy after inactivity window).
* gVisor: Strengthens container boundary for medium interaction without full virtualization.

Escalation Decision Matrix (abbreviated):
| Condition | Route To |
|-----------|----------|
| Simple scan / banner grab | Container only |
| Repeated auth brute force (threshold) | Container (rate limit + telemetry) |
| Successful fake auth (honey credential) | High-interaction VM (observe post-auth) |
| Exploit payload attempt (RCE pattern) | microVM/VM sandbox |
| Binary upload attempt | microVM/VM sandbox |

Data Flow Differences:
| Aspect | Container Tier | VM Tier |
|--------|----------------|--------|
| Event Frequency | High | Lower but richer |
| Depth of Telemetry | Network + protocol + limited command tokens | Full process, filesystem, network, memory metadata |
| Retention | Aggregated after 30 days | Longer for forensic artifacts (anonymized) |

Security Invariants:
* No direct lateral network path container -> VM or VM -> container beyond controlled proxy.
* All outbound from VM passes through egress firewall (deny all default).
* Instrumentation agents never modify attacker-visible responses (avoid detection).

Operational Workflow (Hybrid):
1. Deploy container set (baseline sensors) -> publish limited open ports.
2. Monitor telemetry for escalation triggers (credential success, exploit signature).
3. Spin microVM (pre-warmed pool or on-demand) and attach session.
4. Capture enriched telemetry; schedule snapshot on termination.
5. Sanitize & export indicators; destroy microVM if idle.

Documentation Deliverables (to be added):
* `vm-profiles/base.md` – minimal OS hardening checklist.
* `microvm/firecracker.md` – launch parameters & isolation rationale.
* `sandbox-policies/seccomp-http.txt` – proposed seccomp filter description.
* `deploy/topology-diagram.md` – ASCII + mermaid diagrams.
* `isolation-profiles/airgap-export.md` – procedure for staged artifact extraction.
* `isolation-profiles/standalone-sensor.md` – blueprint for single-purpose off-path node.

Threat Deception Alignment:
* Containers maximize breadth and waste attacker time across multiple faux surfaces.
* VMs provide depth when attacker invests effort, increasing intelligence value per session.

### 5b. Isolation Modes (Standalone / Segmented Sensors)
Goal: Offer deployment blueprints that eliminate or drastically reduce blast radius by separating trap environments from management & analysis planes beyond simple VLANs.

Isolation Levels:
| Level | Name | Description | Use Case | Trade-Off |
|-------|------|-------------|----------|----------|
| L0 | Logical Segmentation | Same host, namespace / network segregation | Dev, quick PoC | Lowest isolation |
| L1 | Host Segmentation | Separate VMs same hypervisor | Standard breadth traps | Moderate isolation |
| L2 | MicroVM Sandboxing | Firecracker/Kata per session | Short-lived deep capture | Overhead managing pool |
| L3 | Dedicated VM Node | Distinct hypervisor host or cloud instance | High-interaction w/ persistence | Higher cost |
| L4 | Standalone Physical / SBC | Physical device (e.g., Pi, NUC) in screened subnet | Edge/remote site telemetry | Logistics (hardware) |
| L5 | Air-Gapped Forensic Export | No direct network to analysis; periodic signed artifact transfer | Sensitive malware analysis | Delayed visibility |

Key Patterns:
1. Standalone Sensor Node (L3/L4):
	* One service role per node (e.g., SSH medium interaction) to simplify attribution.
	* Outbound path: Only to message forwarder OR none (stores local spool). If none, uses staged export job.
2. Air-Gapped Export (L5):
	* Data staging directory -> periodic hash manifest -> manual/controlled transfer -> verification & ingestion.
3. One-Way Relay (Data Diode Concept - logical):
	* UDP or append-only HTTPS POST to collector; collector never initiates connections back.
4. Disposable Sensor Rotation:
	* Pre-baked image; rotate instance ID & external IP daily to diversify target set, retire old sensor after log flush.
5. Multi-Region Isolation:
	* Deploy sensors in different cloud regions/providers; central analysis receives only normalized events (no raw PCAP) to reduce cross-border data issues.

Isolation Control Matrix:
| Control | Container Tier | High-Interaction VM | Standalone Physical | Air-Gap |
|---------|----------------|---------------------|---------------------|--------|
| Egress Policy | Deny + allowlist enrich | Deny all default | Hardware firewall ACL | None (physically absent) |
| Time Sync | NTP (internal) | NTP (internal) | GPS/Local NTP | Manual timestamp alignment |
| Integrity | HMAC events | HMAC + signed snapshots | Signed spool files | Hash manifest + detached signature |
| Patch Cadence | Automated rebuild | Golden image rebuild | Manual / scripted | Offline prep, staged |

Artifact Extraction (Air-Gapped):
1. Generate snapshot / logs -> write to staging.
2. Create manifest: file names, SHA256, sizes, timestamp.
3. Sign manifest (detached signature) with offline key.
4. Transfer (removable media / secure courier) -> verification station.
5. Ingest only if all hashes and signature valid.

Risk Mitigation Enhancements for Isolated Nodes:
* BIOS/UEFI security & secure boot on physical nodes.
* TPM-based attestation (future: remote measurement) before trusting sensor data.
* Rate-limited inbound connections to prevent resource starvation on small SBCs.

Escalation Workflow Integration:
* If container sensor detects high-value behavior -> request token (signed) authorizing dedicated VM spin-up in isolated network; token consumed once to prevent abuse.

Privacy Considerations:
* Isolated nodes should locally tokenize or hash sensitive fields before any export, ensuring raw never leaves boundary.

Future Documentation Targets:
* `isolation-profiles/disposable-rotation.md`
* `isolation-profiles/data-diode-pattern.md`
* `isolation-profiles/tpm-attestation.md`


## 6. Emulated / Deceptive Service Blueprint (Phase 1)
| Service | Exposure | Deception Elements | Telemetry Points |
|---------|----------|--------------------|------------------|
| SSH (banner only + limited auth dialogue) | TCP 22 | Rotating plausible version strings, fake user list subset | Connection start/end, auth attempt (username, method, success=false), client sig hash |
| HTTP (generic app façade) | TCP 80/8080 | Fake login form, /admin panel stub, seeded API key in HTML comment | Request metadata, path, method, headers subset, response code, timing |
| HTTPS (optional) | TCP 443 | Self-signed cert with realistic SANs | TLS handshake params |
| SMB/FTP (low banner) | TCP 445/21 | Minimal handshake, directory illusion | Command sequence, attempted filenames |
| MySQL/Postgres (handshake only) | TCP 3306/5432 | Simulated login error codes | Login attempts, client capability flags |
| Telnet (legacy) | TCP 23 | Weak prompt, MOTD lure text | Session length, commands tokens (tokenized not raw) |

Later phases can add: MQTT, RDP, Redis, Elasticsearch, ICS protocols (carefully), cloud metadata imitation.

## 7. Deception Artifacts
* Honey Credentials: Unique, never used elsewhere; flagged if seen externally (credential leak detection feed integration).
* Honey Filesystem: Placeholder config files with non-sensitive but plausible keys.
* Honey Tokens (external SaaS tokens, canary URLs) with alert webhooks (never granting real access).
* Time-based Lures: Rotating fake log excerpts referencing CVEs to seed attacker curiosity.

## 8. Data & Event Model
Unified Event Envelope (conceptual):
```
{
	event_id, timestamp_utc, sensor_id, src_ip, src_port, dst_port,
	protocol, interaction_level, activity_type, outcome,
	auth: { username?, method?, success? },
	http: { host?, path?, method?, status_code?, user_agent_hash? },
	command: { tokenized_sequence? },
	file: { name?, size_guess? },
	enrich: { geo_cc?, asn?, threat_feed_hits:[...] },
	correlation: { session_id, parent_event_id? },
	raw_captured: false  # Must stay false until privacy review for any PII-bearing data
}
```
Data Governance:
* Pseudonymize potentially sensitive fields (hash + salt for IP before long-term storage, retain raw only transiently in memory for enrichment).
* Enforce schema via JSON Schema validation layer.
* Retention tiers (hot 7 days, warm 30 days aggregated features, cold >90 days statistical only).

## 9. Telemetry Pipeline (Conceptual)
Ingress Sensors -> Local Queue Buffer -> Normalization/Enrichment Stage -> Storage Layers (Hot: document store / Warm: columnar / Cold: object store) -> Alerting & Analytics -> Intelligence Export.

Resilience Controls:
* Backpressure: Drop oldest low-severity events first under saturation.
* Health Probes: Heartbeat events per sensor for liveness.
* Integrity: Event signature (HMAC) before leaving sensor.

## 10. Safety & Risk Mitigations
| Risk | Control |
|------|---------|
| Honeypot used for outbound attacks | Default DENY egress; allowlist only enrichment APIs |
| Privilege escalation in container | Read-only root FS, seccomp/bpf profile, no CAP_SYS_ADMIN |
| Lateral movement to prod | Network segmentation (separate VLAN/VPC), zero trust boundary |
| Sensitive data capture (PII passwords) | Immediate hashing, truncation, discard full credential after tokenizing |
| Legal exposure (jurisdictional) | Geo-fencing optional; disclaimers; log consent banner where required |

## 11. Metrics of Success
* Mean session duration (attacker) > baseline of pure banner traps.
* Percentage of unique source IPs providing at least one credential attempt.
* Distinct tool fingerprint diversity (user-agent hash, SSH client signature).
* False positive rate of alerting < defined threshold (e.g., <2%).
* Time from event to alert < X seconds (target < 10s Phase 2).

## 12. Sample Attack Narratives (Illustrative)
1. Masscan -> Detect open 22 -> SSH brute attempts -> captured weak credential patterns -> enumeration stops.
2. Generic bot -> HTTP GET / -> discovers /login -> posts credential stuffing set -> triggers honey credential alert.
3. Script kiddie -> Telnet login -> attempts 'wget http://...' -> command tokenization identifies downloader pattern -> alert.

## 13. Operational Procedures
Daily:
* Review overnight high-severity alerts (#, trends, new tooling).
* Check sensor heartbeat gaps.
Weekly:
* Rotate honey credentials & tokens.
* Update deception artifacts (new fake logs / config entries).
Monthly:
* Audit data minimization compliance & schema drift.

Incident Handling Workflow (Condensed):
1. Alert triggers (severity algorithm).
2. Triage: Validate sensor integrity & replay event context.
3. Enrichment cross-check (threat feeds, ASN reputation).
4. Classification (noise vs. new TTP pattern).
5. Extract indicators (token-safe) -> share with defensive controls (firewall, detection rules).
6. Lessons learned -> update deception (adjust banners, add artifact).

## 14. Roadmap (High-Level)
Phase 0 (This Repo): Documentation baseline, schemas draft, safety model, hybrid architecture design.
Phase 1: Containerized low/medium interaction service stubs + unified event schema + local storage prototype (no attacker code exec).
Phase 2: Introduce microVM (Firecracker/Kata) pilot for controlled escalation + enrichment + dashboard examples.
Phase 3: Full VM high-interaction profiles (process/file telemetry) + automated snapshot & artifact sanitation pipeline.
Phase 4: Automated adversary emulation injection & regression detection rules + expansion of deception artifacts.
Phase 5: Adaptive routing (ML-assisted escalation decisions) + community anonymized intel sharing format.

## 15. Contribution Guidelines (Pre-Code Stage)
* Open an issue with prefix: [DESIGN], [SCHEMA], [RISK], [DOC].
* Provide rationale, threat model impact, and safety consideration for changes.
* Avoid committing executable payloads, exploit PoCs, or personal data samples.
* Use neutral, professional language and respect all community members.

## 16. Documentation Style
* Use present tense for design assertions.
* Include ASCII diagrams for pipeline proposals.
* All new fields require update to the data dictionary (to be added under `docs/`).

## 17. Ethics & Privacy
* Do not deliberately entrap individuals; passive observation only.
* Immediate discard of clearly personal communications not relevant to security research.
* Publish only aggregated, anonymized statistics externally.

## 18. Frequently Asked (Anticipated)
Q: Why no full high-interaction service now?  A: Risk and operational overhead before safety scaffolding.
Q: Can I expose this on a home network?  A: Only if isolated; ISP ToS may prohibit.
Q: Will malware samples be stored?  A: Not until Phase 3 with dedicated quarantine logic.

## 19. License
See `LICENSE`. Intended for educational & legitimate defensive research.

## 20. Disclaimer
No warranty, express or implied. Using any guidance here is at your own risk. You are responsible for lawful operation.

---
Status: Early prototype – initial container services (HTTP façade, SSH banner, DB handshakes) + event schema & tests implemented. Contributions welcome.

## Additional Deployment Docs
- VM Setup: `deploy/vm-setup.md`
- Cloud-init example: `deploy/cloud-init/high-interaction.yaml`
- Packer template: `deploy/packer/honeypot-base.pkr.hcl`
- Terraform skeleton AWS: `deploy/terraform/main.tf`
- Terraform skeleton Azure: `deploy/terraform/azure/main.tf`
- Terraform skeleton GCP: `deploy/terraform/gcp/main.tf`
