# PicoCart accelerator services: overview

This describes the **current experimental firmware on this branch**, not an
official PicoCart release. For build options and compatibility checks, see
[current firmware and API](accelerator-current.md). For the reasons behind the
additions, see [version history](accelerator-history.md).

PicoCart runs a loadable ARM application alongside a TS2068 Z80 application.
The firmware loads modules, supplies reusable services and moves results through
cartridge memory. Applications own their algorithms, game rules, renderers,
emulated machines and file formats. A compatible application update normally
replaces its APC, or its matching DCK/APC pair, without adding application code
to the firmware.

## Services available now

“Baseline” means the current baseline accelerator build, not every historical
PicoCart UF2. Optional services must be detected on the installed firmware.

| Service | What it provides | Availability / interface | General-purpose uses |
|---|---|---|---|
| Module loading and execution | Validate and activate a module; initialize its data/BSS; run it repeatedly with persistent state. Current complete APC limit: 32 KiB. | Baseline; native ABI 2 and Z80 upload/run mailbox. | Load different games, calculations, simulations or emulators without rebuilding firmware. |
| Basic memory, math and time | Copy, fill, compare, single-precision math functions and a wrapping microsecond clock. | Baseline; legacy ARM `ac_services` table. | Geometry, signal processing, animation and other native calculations. |
| Input and result exchange | 64-byte input, 12,288-byte result and 64-byte palette buffers; copy input packets; run without publishing; prepare and publish separately. Runtime keys occupy input byte zero. | Baseline; ARM call descriptor and Z80 commands 3, 9, 10, 12, 13. | Send parameters or model chunks, calculate results, and keep displayed output stable while preparing another update. |
| Shared PUSH display compiler | Firmware turns result bytes into executable Z80 stores, with changed-region handling, bitmap/ECM formats and vertical clipping. The Z80 executes the code to write HOME RAM. | Baseline; Z80 command 11 and capability flags. | Any compatible graphics application can present output without shipping its own compiler. This is not DMA. |
| Extension discovery | Query a service by ID and major version, then check its returned size/version. | Baseline; `acx_services_available` and `query`. | Select supported features and fall back gracefully across different firmware builds. |
| SYSTEM v1 | Resource limits, invocation/session metadata, timing information and a 64-bit clock. Z80 resource discovery uses command 19 (`ACL1`). | Baseline; `ACX_SYSTEM`. Ticket operations are unsupported; deadlines are advisory. | Size workloads and buffers from actual resources rather than hard-coded application assumptions. |
| MEMORY v1 | Inspect the free arena pool; allocate/free handles; read/write; map/unmap ARM-local memory. Z80 pool discovery uses command 20 (`MEM1`). | Baseline; `ACX_MEMORY`; up to 16 live allocations in the unused tail of the shared 208 KiB module arena. | Framebuffers, guest RAM, caches and working data. It does not add physical RAM or allocate TS2068 HOME memory. |
| Generic presenter | Configure output, present an immutable prepared frame in bounded code pages, acknowledge each page or abort. | Optional `EXPERIMENTAL_GENERAL_PRESENTER`; Z80 commands 21–25. | Different display layouts and larger drawing jobs can share presentation and ownership rules. It is a mailbox endpoint, not an ACX VIDEO table. |
| STORAGE v1 | Claim/release the flash filesystem; list/stat files; open, offset-read/write, flush and close. | Optional `EXPERIMENTAL_IO_PUSH`; `ACX_STORAGE`. One logical open file; up to 512 bytes per read/write. Requires USB eject/disconnect before a native lease. | Save files, datasets, media and disk-image backing stores. Applications interpret the contents; firmware does not implement guest disk formats. |
| Module-owned PUSH v1 | Accept trusted module-generated Z80 drawing code, publish it and track completion/abort with ownership tokens. | Optional `EXPERIMENTAL_IO_PUSH`; private ID `0x50555348`, Z80 commands 26–28. | Reuse transport and lifetime handling for specialized drawing streams. Application-neutral in operation, but still a private experimental interface, not a standardized public ACX service. |

The normal cartridge menu, USB copying and cartridge serving remain board
functions. The USB reload fix improves file-change detection for ordinary
cartridges; it is a loader correction, not a new native service.

## What is not a general-purpose API in this build

- ACX ASSETS, VIDEO, DRAW, AUDIO, INPUT and STATE tables are **not implemented**.
  Their names/IDs in headers are not evidence that a table is available. The
  legacy input and palette buffers still work; they are separate contracts.
- Asynchronous ticket polling/cancellation/release is unsupported. Native calls
  are cooperative and must return; the advisory deadline is not preemption.
- The optional resident 68000 CPU service is private and CPU-specific. It is an
  experimental implementation choice, not a portable general-purpose contract.
- There are no general GPIO, DMA, USB-control or second-core service tables.
  Native modules are trusted code, not sandboxed applications.

## Which reference to use

| Task | Reference |
|---|---|
| Start a module or a Z80 client | [Module programming guide](writing-accelerator-modules.md), then [current API/build differences](accelerator-current.md) |
| Use the original ABI-2 services and PUSH compiler | [Baseline service reference](accelerator-services.md) (historical v2.1 limits) |
| Check SYSTEM/MEMORY types and discovery | [Extension header](../include/accelerator_ext.h), [memory contract](module-memory.md) |
| Use paged presentation | [Presenter mailbox](presenter-mailbox.md), [wire definitions](../include/presenter_mailbox.h) |
| Use storage or module-generated drawing code | [Storage and module PUSH](storage-and-module-push.md), [native tables](../include/accelerator_io.h) |

Always check ABI/structure sizes, query optional tables and inspect mailbox
capabilities. Version labels alone do not establish service availability.
