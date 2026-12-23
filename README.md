# Persona 4 Arena Ultimax — PS Vita Port (Release Package)

Clean release package for the **Persona 4 Arena Ultimax** (`P4UR00021`) static-recompilation port on **PS Vita / PS TV**.

> **No copyrighted game assets are included in this repository.** You must supply your own legally owned Xbox 360 *Persona 4 Arena Ultimax* ISO to generate the data files.

## What's Included
- `p4u-vita.vpk` — PlayStation Vita / PS TV installable VPK (with custom LiveArea icon, background, and START gate logo).
- `scripts/prepare_data.py` — Standalone Python 3 datafile creator that extracts `ux0:data/p4u/` directly from an Xbox 360 ISO (raw disc or trimmed XISO).
- `scripts/xdvdfs.py` — Zero-dependency Xbox 360 XDVDFS reader used by `prepare_data.py`.

## Performance (Verified on Real PS TV Hardware)
| Screen / Mode | FPS | Notes |
|---|---:|---|
| Active 1v1 Arcade R1 combat | **31.7 FPS** avg (**37.8–38.6 FPS** non-refresh) | Full HUD, both fighters, 3D stage, Rise announcer |
| Tutorial R1 (heavy script logic) | **30.1 FPS** non-refresh (**28.3 FPS** avg) | Full HUD, reflections, 3D gym stage |
| Arcade R1 intro | **39.8 FPS** | Median frame time 16.5–17.3 ms |
| Character Select | **49.4 FPS** | Crisp filmstrip thumbnails (`dxt_step=2`) |
| Menus | **88.8 FPS** | Smooth navigation |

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
