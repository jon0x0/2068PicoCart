# Experimental PicoCart accelerator: version history and rationale

This is the history of the accelerator interfaces integrated into this branch.
The v2.x labels below identify development milestones, **not official PicoCart
releases**. Firmware milestone numbers, native ABI 2, transport ABI 1 and the
v1 versions of individual service tables are different version domains.
The QL and C64 experiments developed in parallel; their labels are not one
linear release sequence. See the [service catalogue](accelerator-service-overview.md)
for what is available now and the [current integration guide](accelerator-current.md)
for build profiles and capability checks.

## Recorded milestones

| Milestone | What was added or changed | Why | How it serves other applications |
|---|---|---|---|
| Loadable ABI 2 / runtime v2 | Relocatable native modules, INIT/RUN lifecycle, persistent module state, reusable input/result/palette buffers and shared math/memory/time helpers. Application code moved out of firmware. | Applications needed to change independently of board firmware; the flight renderer was one motivating workload. | A module can implement any compatible native computation. The firmware has no flight-physics or terrain-renderer callback. ABI-1 wrappers are rejected rather than treated as ABI-2 modules. |
| Runtime v2.1 baseline | Input-packet command 12, run-without-publication command 13, and shared command-11 PUSH format/clip extensions. The shared compiler supports bitmap-only output and a selected vertical region as well as two-plane output. | Larger model/parameter transfers need multiple calls without disturbing the live screen; VU-3D also needs rendering inside its existing interface. | Packets carry application-defined bytes, and clipping describes a region rather than a named application. Games, editors and visualizers can reuse the same transport/compiler. |
| Extended discovery / SYSTEM generation, before v2.3 | A query entry appended after the legacy native service prefix; SYSTEM v1 limits and invocation/time information; Z80 resource descriptor command 19. The current extended integration accepts complete APC files up to 32 KiB. | Larger modules need capacity discovery and optional services without repeatedly changing the legacy ABI. | Programs discover resources and supported tables instead of assuming a particular emulator or firmware filename. The checked-in sources do not establish a separate release date or exact introduction revision for every part of this generation. |
| Runtime v2.3 | MEMORY v1 and Z80 memory descriptor command 20; allocation from the unused tail of the 208 KiB module arena, with handles and mapping lifetimes. | Guest RAM/ROM requirements exposed the cost of reserving memory permanently for one machine. | Memory follows the active module's footprint. A small game can use the same pool for framebuffers or data that an emulator uses for guest memory. No permanent QL reservation or additional physical RAM is implied. |
| Experimental v2.6 | Optional generic presenter mailbox, commands 21–25, configuration validation, bounded pages and generation/page acknowledgements. | Presentation needed explicit ownership and bounded batches while preserving prepared output. | The descriptor and handshake describe display work, not a guest CPU. Applications share page transport and completion rules while keeping rendering in their modules. This is not an ACX VIDEO implementation. |
| Experimental v2.7 | Optional STORAGE v1 plus private module-owned PUSH v1 and commands 26–28. | Applications needed file-backed data without copying whole images into scarce SRAM, and specialized drawing code needed a safe publication/acknowledgement lifetime. | STORAGE exposes files and offsets, not QL/C64 disk-controller semantics. Module PUSH transports application-generated code without choosing its renderer, but its private status remains explicit. |
| C64-lineage v2.7.1 USB reload fix | Complete-file fingerprints detect ordinary overwrites even with unchanged size/timestamps; rescans refresh next-boot staging and clear failed staging state. | Copying an updated cartridge could otherwise leave an older cartridge staged. | All supported root cartridge candidates benefit. This changes loader behavior, not the native API or the currently running bus image. |
| Storage v2.9 refinement | Retain the mounted volume/physical file and cache during a lease; detect mount changes; synchronize writes and flush flash before returning. | Repeated close/remount work harmed sequential access, and persistent handles required reliable invalidation and durable completion. | File streaming, saves and image-backed storage all benefit without a new guest-specific service or new STORAGE major version. |
| QL-lineage v2.10 / current combined branch | Integration through the v2.10 experiment, including an opt-in resident 68000 core, with the generic extensions and USB reload fix brought into this fork. Baseline and extended build profiles are documented separately. | Larger emulator experiments needed another implementation option while keeping ordinary accelerator workloads usable. | SYSTEM, MEMORY, storage and presentation remain reusable. The resident CPU core and optional bus-timing model are CPU-specific experiments and **are not** presented as general-purpose API additions. |

Intermediate labels such as v2.4, v2.5 and v2.8 are not assigned invented API
changes here. The storage reference records that v2.7/v2.8 closed/unmounted
after calls, before the v2.9 refinement. Individual historical guides retain
their original measurements; those are not new hardware validation of the
combined firmware.

## Why these are general-purpose additions

The recurring design is to put reusable mechanisms in firmware and application
policy in modules. A memory pool knows allocation sizes and lifetimes, not the
layout of a guest machine. Storage knows paths, offsets and byte counts, not
disk-image formats. Presentation knows buffers, output layouts and completion
tokens, not how an application produced its pixels. Discovery describes the
installed build so applications can choose supported paths.

“General-purpose” describes that separation; it does not mean every proposed
service exists, every interface is stable, or every optional feature is enabled.
The [service catalogue](accelerator-service-overview.md) states those boundaries.

## Compatibility and implementation record

The extended integration preserves native ABI 2, transport ABI 1, the 64-byte
legacy service prefix, the 48-byte call descriptor and legacy commands 1–13.
The extended ARM table adds discovery after that prefix. New callers check its
size, query service major versions and inspect returned table sizes. Z80 clients
probe feature flags/descriptors. Existing 16 KiB packaging tools remain a legacy
workflow; the current extended packager supports the 32 KiB envelope.

Fork commits provide the integration trail, rather than pretending each imported
milestone was a separate release in this repository:

- `5720e7a`: optional ABI-2 runtime, clients and native examples.
- `24111ec`: runtime and shared PUSH compiler integrated into the normal firmware build.
- `d9b7fe3`: shared service reference and development-skill link.
- `688b4f4`: extended services and USB cartridge reload fixes integrated.
- `d5a1922`: branch explicitly labelled Experimental PicoCart firmware.

Supporting contracts: [ABI 2](accelerator-v2.md), [v2.1 shared services](accelerator-services.md),
[MEMORY v2.3 milestone](module-memory.md), [presenter v2.6 milestone](presenter-mailbox.md),
[STORAGE/PUSH and v2.9 refinements](storage-and-module-push.md),
[USB reload correction](PICOCART_USB_RELOAD.md), and
[imported source manifest](accelerator-source-provenance.json).
