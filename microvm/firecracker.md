# microVM (Firecracker) Notes

Purpose: Introduce a middle-ground isolation layer (microVM) for short-lived high-interaction escalation sessions with lower overhead than full VMs.

## Characteristics
- KVM-based, minimal device model -> reduced attack surface.
- Fast startup (<200ms typical) enabling on-demand escalation.
- Each session isolated with its own kernel + rootfs.

## Proposed Use
- Launch upon detection of exploit attempt or honey credential success.
- Provide controlled shell environment with monitored filesystem.
- Destroy after inactivity timeout (e.g., 10 minutes) or manual end.

## Launch Parameters (Conceptual)
- vCPU: 1
- Memory: 256-512MB
- Rootfs: read-only base + writable overlay (tmpfs / copy-on-write).
- Network: TAP interface with policy routing (egress blocked by default).

## Telemetry Integration
- Agent streams events (JSON) to host over vsock -> host forwarder -> collector.
- vsock channel is unidirectional from guest to host for events; control plane minimal.

## Security Considerations
- Keep Firecracker version pinned; monitor CVEs.
- Use dedicated cgroup per microVM; enforce CPU & memory quotas strictly.
- Validate kernel image signature.

## Lifecycle
1. Prepare rootfs snapshot.
2. Spawn microVM on trigger.
3. Inject session correlation ID via metadata file.
4. Run limited interaction agent & shell stub.
5. Collect telemetry until termination condition.
6. Flush buffers, export manifest, destroy microVM.

## Future Enhancements
- Template pool (warm microVMs) to reduce cold start.
- Encrypted overlay for sensitive artifact staging.

Status: Concept phase.
