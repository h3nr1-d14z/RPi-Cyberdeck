# AGENTS.md — RPi-Cyberdeck

Instructions for AI coding agents working in this repository.

## What this repo is

DIY pocket Linux terminal ("cyberdeck"): Raspberry Pi Zero 2 W + BlackBerry 9900 keyboard +
Avago ADBS-A320 optical trackpad + bare 4" 720×720 ST7701 panel on DPI, powered by
IP5306 + Nokia BL-5C. Cost-optimized, build-it-yourself variant of ZitaoTech's
HackberryPi Zero (~$65–125 BOM, +~$22 with the PiHut panel, vs $135–165 assembled).

**Status (2026-11):** design phase. Schematics + netlists exist and are validated
(real KiCad 10 ERC = 0 errors; exported netlists match generated `.net` files node-for-node).
Firmware remap v2 compiles on QMK master and a prebuilt `.uf2` is committed.
Carrier includes the panel FPC (Omron XF2M-4015-1A), VCI LDO and a constant-current
backlight boost (all sourced from the TL040HDS20 datasheet + Hackberry Q10 schematic — see
`docs/display.md`). **Not yet done (needs physical parts):** custom footprints, PCB layout,
9900 flex probing (J1), the 13→17 pad mapping of the trackpad FPC (FH35C-17S). The
"checklist before paying for PCBs" in `hardware/README.md` is the gate for ordering.

## Repository map

| Path | What |
|---|---|
| `README.md` | Human overview (Vietnamese), architecture mermaid, credits |
| `docs/BOM.md` | Parts list with cheapest sourcing links (AliExpress/eBay/LCSC/Shopee VN) |
| `docs/pinout.md` | Pi GPIO allocation, carrier pogo pad map (physical pad ↔ BCM), pogo geometry |
| `docs/keyboard.md`, `docs/trackpad.md`, `docs/display.md`, `docs/power.md` | Per-subsystem design notes |
| `hardware/keyboard/{keyboard.kicad_sch,keyboard.net}` | Keyboard PCB (RP2040 + 8×7 matrix + trackpad) |
| `hardware/carrier/{carrier.kicad_sch,carrier.net}` | Pogo-pin carrier for Pi Zero 2 W (power + DPI + I2C) |
| `tools/gen_pcb.py` | **Generator + validator for all 4 hardware files** |
| `hardware/README.md` | Generated-file status, custom footprints to draw, flex probing procedure, SW↔matrix table |
| `firmware/remap-v2/{keyboard.json,config.h,trackpad.c,keymap.c,README.md,prebuilt/*.uf2}` | Drop-in QMK files with the pin remap + upstream bug fixes applied |
| `firmware/README.md` | QMK build procedure + remap rationale |

Human-facing docs are in **Vietnamese**; keep that convention. Commit subjects in English.

## CRITICAL: hardware/ files are generated — never hand-edit

`hardware/**/*.{net,kicad_sch}` are emitted by `tools/gen_pcb.py`. The design tables at the
top of that script (ROWS/COLS/POS/U1_NETS/BCM2PAD/CARRIER_BCM/DOME_CELL) are the single
source of truth.

```sh
python3 tools/gen_pcb.py          # regenerate all 4 files + structural validation
python3 tools/gen_pcb.py --check  # validate existing files only
```

Any hardware change = edit the tables → rerun the script → commit script + outputs together.
`gen_pcb.py` validates cross-file consistency (labels ↔ nets, every label sits on the pin of
its node — positions computed from the `lib_symbols` embedded in the `.kicad_sch`, every node
is a real libpart pin, no pin on two nets, footprints) plus domain invariants; do not bypass
it. UUIDs are deterministic (uuid5), so regenerating with unchanged tables yields no diff.

## Domain facts (do not re-derive, do not break)

- **BCM GPIO ≠ physical header pad.** GPIO0 is pad 27, GPIO1 is pad 28… full map in
  `docs/pinout.md` and `BCM2PAD` in `gen_pcb.py`. The carrier places pogo pins by physical pad.
- **DPI overlay** `vc4-kms-dpi-hyperpixel4sq` (in-tree RPi kernel overlay) uses **all of
  GPIO0–27**: DPI `dpi_18bit_cpadhi_gpio0` = GPIO 0–9, 12–17, 20–25 (verified in rpi-6.6.y
  `broadcom/bcm270x.dtsi`); SPI panel-init SCK 27 / MOSI 26 / CS 18; backlight 19; i2c-gpio
  SDA 10 / SCL 11. No spare Pi GPIO. The carrier carries all 28 GPIOs + 6 power pads = 34
  pogo pins. (An earlier version wrongly claimed DPI = 0–21 with 22–25 spare.)
- **RP2040-Zero module**: only GP0–15 and GP26–29 are exposed on its edges (20 GPIOs).
  GP16 is wired to an on-board WS2812 (forbidden for us); GP17–25 exist only as bottom
  solder pads. The firmware remap v2 uses exactly those 20 edge pins:
  rows GP1–8, cols GP9–15, trackpad I2C1 SDA/SCL = GP26/27 (set in remap `config.h`),
  trackpad RESET GP28, TP backlight GP29 (LED sink: LOW = on), keyboard backlight GP0
  (PWM slice 0 channel A → `PWMD0`/`RP2040_PWM_CHANNEL_A`). Trackpad MOTION is left
  unconnected (firmware polls `REG_MOTION`), SHTDWN is tied to GND. Full table in
  `firmware/remap-v2/README.md`. If you move `backlight.pin`, the PWM driver/channel in
  `config.h` must move with it.
- **Keyboard matrix**: 8×7 = 42 key positions, COL2ROW diodes; order matches the `LAYOUT`
  array in ZitaoTech's `info.json` (now `keyboard.json`) — do not reorder (VIA's `via.json`
  depends on it). Dome switch = matrix cell (7,5) via trackpad flex pins 1/2 + D43; it is
  NOT in `LAYOUT` — `keymap.c` maps it to `MS_BTN1` by matrix position. `J1` (9900 flex)
  has NO net assignment yet: the 9900 flex pinout is not publicly documented; it must be probed by continuity when parts arrive,
  then ROW/COL nets are assigned in `gen_pcb.py` tables.
- **QMK master requires `keyboards/bb9900/keyboard.json`** — without it the CLI fails with
  `Invalid keyboard`. Delete upstream `info.json` (lint error if both exist).
  `qmk lint` then only reports "keymap via should not exist" (QMK repo policy; harmless).
- **Diode pin numbering follows KiCad: pin 1 = K (cathode), pin 2 = A.** Every diode
  footprint has pad 1 = cathode. An earlier version used 1 = A, which would have put all 43
  matrix diodes in backwards; the lib_symbol_mismatch ERC warnings hid it. When adding a
  part, check its pin numbering against the stock KiCad symbol and footprint pad numbers.
- **Panel (TL040HDS20)**: 40-pin 0.5 mm FPC; colour map follows Hackberry (GPIO4–9 = R,
  12–17 = G, 20–25 = B); RESET via RC; SPI SDA/SCK only via solder jumpers JP1/JP2 (open by
  default, as on Hackberry); backlight = 2×4 LEDs, 40 mA total, VF ≤ 14 V, driven by
  MT3540 in constant-current mode (R2 = VFB / 40 mA) with an 18 V zener OVP.
- **Pogo tips**: Pi header pads are ~1.0 mm drilled holes; use cup/crown tips ≥ 1.2 mm
  (P75-A2 / P75-Q), never the spear B1.
- **gen_pcb.py emits lib-symbol pins with negated Y** (`AMIR` map, see comment): KiCad
  lib-symbol space is Y-up while schematic space is Y-down. This is correct and was the
  cause of a net-cross-contamination bug once (labels landed on mirrored pins). Do not
  "fix" the negation.

## Verification commands

Run after any change; all are cheap (seconds) except a full firmware build (~1 min).

```sh
# 1. hardware consistency
python3 tools/gen_pcb.py --check

# 2. ERC with real KiCad (kicad-cli). KiCad binary location on this machine:
#    ~/Applications/KiCad.app (persistent) or /tmp/KiCad.app (ephemeral).
#    If missing: brew fetch --cask kicad, then hdiutil attach the cached dmg and use
#    the app directly from the mount — no sudo available/needed.
KC=~/Applications/KiCad.app/Contents/MacOS/kicad-cli   # adjust if needed
"$KC" sch erc --severity-error -o /tmp/erc_kb.rpt hardware/keyboard/keyboard.kicad_sch
"$KC" sch erc --severity-error -o /tmp/erc_cr.rpt hardware/carrier/carrier.kicad_sch
# Expect: "Found 0 violations" for both. Full-severity ERC (no --severity-error) still shows
# expected warnings: missing `custom` libs, lib_symbol_mismatch (embedded vs stock symbols),
# and 26 isolated_pin_label on the carrier (panel connector not designed yet).

# 3. netlist cross-check (export from schematic, compare nodes vs .net files)
"$KC" sch export netlist --format kicadsexpr -o /tmp/exp_kb.net hardware/keyboard/keyboard.kicad_sch
# Then diff net names + node sets against hardware/keyboard/keyboard.net
# (ignore KiCad's `unconnected-(...)` nets — those come from intentional no_connect markers).
```

## Firmware build environment (machine-specific, may need re-setup)

- QMK CLI: venv at `~/.qmk-venv` (`pip install qmk`). Firmware checkout: `~/qmk_firmware`
  (set `qmk config user.qmk_home=$HOME/qmk_firmware` — otherwise every command fails with
  `Invalid keyboard`).
- Build steps are documented in `firmware/remap-v2/README.md`. Copy ZitaoTech's `bb9900`
  folder, overwrite with remap-v2 files (including `keyboard.json`), then:
  `qmk compile -kb bb9900 -km via`.
- **ARM toolchain**: Homebrew's `arm-none-eabi-gcc` lacks newlib, and this machine's host
  linker is broken (CommandLineTools SDK tbd mismatch — native compiles fail for ANY project).
  Use the official ARM package instead: `brew fetch --cask gcc-arm-embedded`, then
  `pkgutil --expand-full <cached .pkg> /tmp/armpkg` and prepend `/tmp/armpkg/Payload/bin`
  to PATH. No sudo exists on this machine — anything requiring an installer/admin password
  will fail; always prefer pkgutil expansion or bottle installs.
- Upstream source gotchas already patched in remap-v2 (see its README): renamed GPIO/I2C
  helpers, `KC_BTN*` → `MS_BTN*`, and `isScrollMode/isBoostMode/isSlowMode` which upstream
  references but never defines (we define + implement them).

## Working conventions

- Generated + hand-written changes go in the same commit.
- After editing any doc table that mirrors a hardware fact (e.g., pad map), sync it with the
  tables in `gen_pcb.py` — the script's validator only checks internal consistency.
- Don't add hardware assumptions without a source: pinouts came from the RPi kernel overlay
  dtsi, Waveshare RP2040-Zero schematic, `stolen/blackberry_trackpad` notes, and ZitaoTech's
  MIT repos (all linked in `README.md` → Credits). Keep upstream MIT notices in forks.
