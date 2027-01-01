---
name: lean-environments
description: Use by default for virtual machine (VM) and container work, including Linux, Windows, Dockerfiles and Docker Compose.
---

# Lean VMs and containers

Keep plans and inspections read-only. For routine runs, reuse the selected environment without changing packages, snapshots or persistent data.

## Build or slim

Check clients, jobs, rollback options and host free space. Use dynamic or sparse VM disks and budget for growth. Obtain approval before interrupting live shares. Drain clients and preserve data, permissions and SMB/NFS configuration.

Pin a maintained official minimal image matching the architecture, edition and workload. Use VMs for kernel, driver and boot tests. Review transitive dependencies and install only workload requirements.

### Linux

Prefer minimal cloud images. Use APT `--no-install-recommends` or DNF `--setopt=install_weak_deps=False`. Avoid desktop packages on headless guests. Reboot and verify kernel, drivers, page size (16 KiB where required) and applicable FUSE and share mounts. Clear installer caches and trim supported filesystems before sealing.

### Windows after installation

- Check pending restarts and checkpoint ancestry. Preserve a recovery point. Never edit a parent disk with children.
- Inventory provisioned Appx packages and per-user installs separately. Remove exact targets only after checking publisher, dependencies, removability and saved data.
- Use supported servicing tools. Preserve updates, recovery, activation, security, drivers, networking, guest integration and frameworks. Avoid irreversible resets.
- Reboot and recheck both inventories, servicing health, security and management.

### Docker and Compose

Use multi-stage builds. Copy only runtime files and libraries. Start `.dockerignore` with `**`, then re-include only exact files needed by `COPY` or `ADD`. Directory exceptions admit nested secrets and caches. Use secret mounts, clean metadata in the install layer and prefer non-root execution.

Clean up each build's intermediate containers on success and failure. Send `rm=1&forcerm=1` on Docker Engine build requests, including through Portainer. Use `docker build --force-rm` where the legacy builder can run. BuildKit manages its own intermediates. Use `docker run --rm` for disposable jobs. Test the failure path with a mock endpoint or isolated builder and preserve sanitized build errors.

Protect volumes and bind mounts. Avoid global pruning and `down -v`. Isolate destructive tests with separate projects and copied data.

## Verify

Test a fresh candidate against the workload, permissions and persistence before promotion. Restore prior service and power states. Keep rollback copies until retirement is authorized. Report changes and gaps. Compare package lists and image or guest sizes separately from measured host allocation. Shared layers and checkpoints distort totals.
