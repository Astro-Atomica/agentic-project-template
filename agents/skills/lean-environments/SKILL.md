---
name: lean-environments
description: Use by default when inspecting, creating, running, testing, rebuilding, or slimming virtual machines or containers, including Windows guests, Linux guests, Dockerfiles, Docker Compose, and image builds. Skip unrelated host work and passing mentions of containers.
---

# Lean virtual machines and containers

Match the requested operation. An inspection or plan stays read-only. For a routine run, reuse the selected environment and leave its packages, snapshots and data intact. Apply the build guidance when creating or changing an image.

## Before provisioning

- Identify the host and guest, architecture, edition, kernel and page size, runtime, required services and acceptance tests. Check the project's concurrency rules, available RAM and storage, running clients and active jobs.
- Record the source image and digest, explicit packages, allocated host bytes, guest usage and any persistent volumes or shares. Distinguish a sparse disk's limit from allocated space. Shared layers, clones and checkpoint parents can make summed sizes misleading.
- Use a maintained, official minimal image compatible with the workload. Check provenance and pin a version or digest. Preserve platform coverage. A container shares its host kernel and cannot replace a guest for kernel, driver, boot or desktop tests.
- Start with the smallest proven dependency set. Give each explicit addition a workload or test justification. Keep compilers and graphical tools out of runtime or headless images unless required. Exclude office suites, games, consumer apps and unrelated services by default.

## Choose the relevant path

### Linux guests

Prefer cloud images with a compatible bootloader, cloud-init and required drivers. Disable optional recommendations for APT and weak dependencies for DNF during provisioning. Check the resolved transaction, including transitive dependencies. Add missing packages individually when a test demonstrates the need. Keep separate graphical and headless profiles where the package contract permits. Validate the running kernel and page size after reboot. Clear disposable installer caches and issue filesystem TRIM where supported before shutting down the base.

### Windows guests after installation

Use official media for the target edition. Use Server Core only for compatible server workloads. Preserve Home, Pro and Enterprise when the test exercises those editions. Avoid third-party stripped images.

1. Inventory provisioned Appx packages, installed packages by user, optional features, capabilities, pending restarts and checkpoint ancestry. Establish a recoverable baseline before servicing. Prefer an isolated copy for existing test machines.
2. Select exact package identities for unused consumer apps. Verify publisher, dependencies, removability and user data. Removing provisioning affects future profiles. Check existing profiles separately and preserve user-installed apps and data outside the request. Never pipe the entire inventory into removal.
3. Retain servicing and recovery, activation, security protections, updates, drivers, integration services, networking, shell, app frameworks and required installers. Use supported Windows servicing tools. Avoid irreversible component resets, blanket service changes and manual deletion of system folders.
4. Restart and verify edition, servicing health, security, guest management and the actual workload. Recheck both package inventories. Reclaim unused blocks only with supported tools for the current disk and checkpoint layout. Never edit a parent disk with children. Report guest savings separately from host savings.

### Docker and other containers

Use a trusted minimal runtime compatible with the required ABI, certificates, time zones and native libraries. Use separate build and runtime stages. Copy only the runtime closure. Exclude local caches, secrets and outputs from the build context. Keep package metadata cleanup in the installation layer. Use build secrets and cache mounts when supported. Prefer a non-root runtime with only required capabilities. Preserve named volumes, bind mounts and other projects' images. Avoid host-wide prune operations.

## Validate and hand over

Build beside the current environment when possible. Boot a fresh clone or run a fresh container with representative data. Check entry points, service readiness, persistence, permissions and the project's real tests. Compare manifests and disk use against the baseline. Promote only passing candidates. Keep rollback material until retirement is authorized, and restore prior service and power states. Report exact changes, exceptions, failed or skipped tests, and any unresolved storage or data risks.
