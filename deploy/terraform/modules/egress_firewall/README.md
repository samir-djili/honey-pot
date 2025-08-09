# Egress Firewall Module (Cross-Cloud Concept)

Purpose: Enforce default-deny outbound policy with minimal allowlist for honeypot telemetry.

Module abstracts provider-specific resources to produce a list of rule IDs and outputs for referencing in VM security groups / NSGs / firewall rules.

Status: Conceptual skeleton. Implementation will vary per provider.
