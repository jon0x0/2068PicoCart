# Shared JPEG and H264 accelerator runtime — media v0.3

## Clock choice: 252 or 300 MHz

Start with the **252 MHz UF2**, especially if the 300 MHz build has been
unstable on your PicoCart. Both contain the same JPEG/H264 services and bus
fixes. Both are overclock profiles; the lower clock is an alternative rather
than a guarantee of stability on every board. Keep the 300 MHz build available
for boards that run it reliably. MENU opens the cartridge menu at the selected
clock; it does not select a slower speed.

The new 252 MHz shared build passed image-layout/SRAM checks and actual ARM
firmware tests with JPEG in all three modes and H264 in ECM and Mode 9.
It has not received new physical hardware qualification. The original 300 MHz
physical boot/storage checks remain specific to that build. Functional-model
timings are not hardware frame rates. The 150 MHz recovery download remains
available through BOOTSEL.

These are regular shared media firmware images, distinct from dedicated DOOM
firmware, which replaces normal cartridge storage.

This experimental media branch extends the loadable ABI-2 runtime. Both services
use the SAME firmware: switch the matching DCK/APC cartridge pair to select JPEG
or H264. There is no per-algorithm UF2. Applications and complete source are at:

- H264 player/converter: https://jon0x0.github.io/ts2068/accelerator/picocart/h264/
- JPEG viewer/PUSH cache: https://jon0x0.github.io/ts2068/accelerator/picocart/jpeg/
- Firmware guide/downloads: https://jon0x0.github.io/ts2068/accelerator/picocart/media-firmware/

## Changes

- Generic bulk-input command 29 (4096-byte packets / 4092 application bytes),
  shared staging workspace and larger 69,632-byte complete module-file allowance.
- Existing 208 KiB module RAM limit; unchanged ABI-2 loadable module contract.
- Raw publication format 3 for module-generated HDMI PUSH bands; retains ECM,
  ULA+, generated PUSH output, I/O PUSH and general presenter support.
- Physical cartridge bus park/resume (YLD1), necessary when MegaBank is mapped;
  the physical buffer is not gated by the Z80's BE signal alone.
- Strobe-qualified read/write server from the H264 overclock work; the last
  active write sample is committed instead of relying on a CPU delay loop.
- Default 300 MHz / 1.20 V core, flash divider 6 (50 MHz flash). MENU selects the
  cartridge menu without lowering the clock. PLL/setup failure retains stock
  150 MHz fallback. Explicit builds support 150, 200, 252 and 300 MHz.

The 300 MHz build booted on the user's RP2350B PicoCart and USB file writes were
read back successfully. Hardware video/JPEG operation has been reported during
this project; latest mode-specific speed figures remain software-model results.
GPIO/bus simulation and functional tests do not qualify every board or clock.

## Build (Linux/WSL)

Use the Pico SDK and ARM GNU toolchain. The board target is RP2350 PicoCart.

```sh
cmake -S firmware/romemu -B build/media-300 \
  -DPICO_SDK_PATH=/absolute/path/to/pico-sdk -DPICO_NO_PICOTOOL=1 \
  -DPICOCART_CLOCK_MHZ=300 -DEXPERIMENTAL_VIDEO_STREAM=ON \
  -DEXPERIMENTAL_IO_PUSH=ON -DEXPERIMENTAL_GENERAL_PRESENTER=ON \
  -DEXPERIMENTAL_PUSH_ATTRIBUTES=ON -DEXPERIMENTAL_AJTAJI_CORE=ON \
  -DPICOCART_VERSION=video-clock-profiles-v0.3-fast-default -DROM_IMAGE=
cmake --build build/media-300 -j4
python3 tools/uf2.py --source build/media-300/romemu.bin \
  --output build/PicoCart-300MHz-default.uf2 --limit 0x80000
```

For the matching 252 MHz build, use `-DPICOCART_CLOCK_MHZ=252`,
`build/media-252` and output `PicoCart-252MHz-default.uf2` in the commands above.
The flash divider is 4 (63 MHz); the core target remains 1.20 V.

## Install and revert

Enter BOOTSEL and copy the firmware UF2 to the RP2350 boot volume, not the normal
PICOCART filesystem. Firmware writes stay below 0x10080000. Cartridge storage
and configuration are above that boundary. The installed update was verified
with byte-for-byte comparison of that preserved 1.5 MiB region.

For stock speed, install the published 150 MHz recovery UF2 through BOOTSEL.
Do not use an older generic ROM-only firmware with these accelerator modules.
Full instructions, checksums and source are linked from the firmware guide.
Existing non-media applications retain their own tested firmware requirements;
this media build does not establish new QL/C64 compatibility claims.

The runtime keeps its existing license and notices; TinyH264 and the JPEG/RPC
algorithms are separate GPL loadable modules distributed with their own source.

Startup tests: `python3 tests/test_media_clock_profiles.py` (host GCC required).
Sanitized clock/ABI evidence is in `docs/evidence/`; no device backups or serial logs are published.

## Current cartridge selection and future integration

JPEG acceleration currently requires selecting the PicoCart JPEG DCK/APC pair.
H264 requires selecting PicoCart Video Services. The common UF2 supplies the
runtime; it does not expose these algorithms as always-on standard commands.
We plan to investigate making these standard PicoCart services callable without
selecting a dedicated cartridge image. That integration is future work; both
matching cartridge pairs and the selection step are still required today.
