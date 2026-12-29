# Persona 4 Arena Ultimax — PS Vita Port (Release Package)

Clean release package for the **Persona 4 Arena Ultimax** (`P4UR00021`) static-recompilation port on **PS Vita / PS TV**.

> **No copyrighted game assets are included in this repository.** You must supply your own legally owned Xbox 360 *Persona 4 Arena Ultimax* ISO to generate the data files.

## What's Included
- `p4u-vita.vpk` — PlayStation Vita / PS TV installable VPK (with custom LiveArea icon, background, and START gate logo).
- `scripts/prepare_data.py` — Standalone Python 3 datafile creator that extracts `ux0:data/p4u/` directly from an Xbox 360 ISO (raw disc or trimmed XISO).
- `scripts/xdvdfs.py` — Zero-dependency Xbox 360 XDVDFS reader used by `prepare_data.py`.

## What's New in v1.4
- **Freezes fixed:** with `p4u_fps.txt` on the memory card, v1.3 could stop for 0.3–0.4 seconds again and again. The FPS log no longer holds up the game.
- **Flicker fixed:** black patterns no longer flash at the bottom of the screen, and the black bars of the fight intro are steady.
- **Missing effects fixed:** Yukari's arrows and the wind of her Persona are visible.
- **Shadow Frenzy fixed:** the floor no longer turns black, and the screen gets its sepia color.
- **Faster in heavy fights:** fewer and smaller dips below 30 FPS.

### From v1.3
- Versus playable at 30+ FPS on average, voices and effects at the right pitch, the Versus character select crash fixed, and the intro plays once.

## Performance (Measured on Real PS TV Hardware)
Computer-controlled fights at the standard 444 MHz clock. "Slowest" is the slowest stretch of about one second.

| Mode | Average | Slowest | Time under 30 FPS |
|---|---:|---:|---|
| Versus (all 13 stages) | **41–50 FPS** | 26–34 FPS, depending on the stage | 0–4% |
| Golden Arena | **39–41 FPS** | 20 FPS, for a moment as a round starts | 2–5% |
| Arcade | **42 FPS** | 25 FPS | about 7% (one short run) |
| Score Attack | **42 FPS** | 30 FPS, not counting one loading pause | about 1% (one short run) |

### Known issues
- Heavy fights can still dip to 25–29 FPS for a moment.
- Training, Challenge and Story were not measured on this version.
- The Shadow Frenzy fix was seen working on 11 of the 13 stages. The effect did not come up in tests on the other two.
- Tested on PS TV only. Reports from a handheld PS Vita are welcome.

## Requirements
- Modded PS Vita or PS TV (HENkaku / Enso, VitaShell).
- **Python 3.8+** (standard library only; no `pip` packages required).
- **XexTool** (`xextool` / `XexTool.exe`) to decrypt/decompress `default.xex` → `default.exe`.
- A legally dumped Xbox 360 ISO of **Persona 4 Arena Ultimax (USA)**.

## Quick Start

### 1. Create the game data folder from your Xbox 360 ISO
```bash
python scripts/prepare_data.py "Persona 4 Arena Ultimax (USA).iso" -o out/p4u
```
If `xextool` is not on your `PATH`, pass it explicitly:
```bash
python scripts/prepare_data.py "Persona 4 Arena Ultimax (USA).iso" -o out/p4u --xextool /path/to/xextool
```
This creates:
```text
out/p4u/
├── default.exe     # Base PE image extracted from default.xex
├── p4au.index      # XDVDFS offset/descriptor index
├── assets/         # Extracted game files
└── saves/          # Save data directory
```

### 2. Copy data to your PS Vita / PS TV
Copy the contents of `out/p4u/` to:
```text
ux0:data/p4u/
```

### 3. Install & launch
1. Copy `p4u-vita.vpk` to `ux0:` and install it via **VitaShell**.
2. Launch **Persona 4 Arena Ultimax** from the LiveArea homescreen!

**Updating from an older version:** install the new VPK over the old one. `ux0:data/p4u/`, including your saves, stays as it is.

## Optional Release-Mode FPS Logging
To log periodic FPS without enabling debug mode, create an empty file at:
```text
ux0:data/p4u_fps.txt
```
The game measures every 120 frames and adds the results to `ux0:data/p4u_fps_out.txt` about every 10 seconds.

## License
The scripts and documentation in this repository are licensed under the [MIT License](LICENSE). This license does **not** cover any game-derived binary contents inside `p4u-vita.vpk` or any third-party intellectual property.

## Disclaimer
This project is an unofficial fan-made port for preservation and educational purposes. *Persona 4 Arena Ultimax* and related trademarks belong to ATLUS / Arc System Works / SEGA.
