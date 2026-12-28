# Persona 4 Arena Ultimax — PS Vita Port (Release Package)

Clean release package for the **Persona 4 Arena Ultimax** (`P4UR00021`) static-recompilation port on **PS Vita / PS TV**.

> **No copyrighted game assets are included in this repository.** You must supply your own legally owned Xbox 360 *Persona 4 Arena Ultimax* ISO to generate the data files.

## What's Included
- `p4u-vita.vpk` — PlayStation Vita / PS TV installable VPK (with custom LiveArea icon, background, and START gate logo).
- `scripts/prepare_data.py` — Standalone Python 3 datafile creator that extracts `ux0:data/p4u/` directly from an Xbox 360 ISO (raw disc or trimmed XISO).
- `scripts/xdvdfs.py` — Zero-dependency Xbox 360 XDVDFS reader used by `prepare_data.py`.

## What's New in v1.3
- **Versus is playable at 30+ FPS.** Fights used to draw at 13–27 FPS. They now average 41–50 FPS, depending on the stage.
- **Sound fixed:** voices and effects no longer repeat or play too low.
- **Crashes and freezes fixed:** the Versus character select crash, plus crashes and freezes during longer fight sessions.
- **Graphics fixes:** character shading, story backgrounds and name plates, and stage parts that stayed black.
- The intro no longer plays twice.

## Performance (Measured on Real PS TV Hardware)
Computer-controlled fights at the standard 444 MHz clock. "Slowest" is the slowest stretch of about one second during a fight. Short loading pauses as a fight or round starts are not counted.

| Mode | Average | Slowest | Notes |
|---|---:|---:|---|
| Versus (10 stages, different opponents) | **41–50 FPS** | about 30 FPS | Game speed 98–101% |
| Score Attack | **41 FPS** | 30 FPS | Measured on an earlier test build |
| Golden Arena | **38–39 FPS** | 27 FPS | About 3% of fight time is under 30 FPS |

### Known issues
- Golden Arena can dip to 26–30 FPS in the heaviest fights.
- One test session had four short freezes of 0.3–0.4 seconds. The cause is not known yet.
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

## Optional Release-Mode FPS Logging
To log periodic FPS without enabling debug mode, create an empty file at:
```text
ux0:data/p4u_fps.txt
```
Results are appended every 120 frames to `ux0:data/p4u_fps_out.txt`.

## License
The scripts and documentation in this repository are licensed under the [MIT License](LICENSE). This license does **not** cover any game-derived binary contents inside `p4u-vita.vpk` or any third-party intellectual property.

## Disclaimer
This project is an unofficial fan-made port for preservation and educational purposes. *Persona 4 Arena Ultimax* and related trademarks belong to ATLUS / Arc System Works / SEGA.
