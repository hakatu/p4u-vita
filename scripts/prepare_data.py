#!/usr/bin/env python3
"""
prepare_data.py -- Build ux0:data/p4u/ for the Persona 4 Arena Ultimax PS Vita port
from your own legally dumped Xbox 360 ISO (raw disc or trimmed XISO).

Usage:
  python scripts/prepare_data.py "Persona 4 Arena Ultimax (USA).iso" -o out/p4u

Optional flags:
  --xextool PATH    Path to xextool binary (used to convert default.xex -> default.exe)
  --skip-assets     Only regenerate p4au.index and default.xex/default.exe
  --verify-only     Verify an existing output directory without extracting
"""

import argparse
import os
import shutil
import subprocess
import sys

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

import xdvdfs

CHUNK_SIZE = 1024 * 1024  # 1 MiB streaming copy


def stream_file(vol, sector, size, dst_path):
    """Stream a single file out of the XDVDFS volume without loading it all into RAM."""
    os.makedirs(os.path.dirname(dst_path) or ".", exist_ok=True)
    vol.f.seek(vol.base + sector * xdvdfs.SECTOR)
    remaining = size
    with open(dst_path, "wb") as out:
        while remaining > 0:
            chunk = vol.f.read(min(CHUNK_SIZE, remaining))
            if not chunk:
                raise IOError(f"unexpected EOF while reading {dst_path}")
            out.write(chunk)
            remaining -= len(chunk)


def find_xextool(explicit_path):
    if explicit_path:
        if os.path.isfile(explicit_path):
            return explicit_path
        raise SystemExit(f"error: --xextool path not found: {explicit_path}")
    for candidate in ("xextool", "XexTool.exe", "xextool.exe"):
        found = shutil.which(candidate)
        if found:
            return found
    local_candidates = (
        os.path.join(SCRIPT_DIR, "XexTool.exe"),
        os.path.join(SCRIPT_DIR, "xextool"),
        os.path.join(SCRIPT_DIR, "..", "tools", "XexTool.exe"),
        os.path.join(SCRIPT_DIR, "..", "tools", "xextool"),
    )
    for path in local_candidates:
        if os.path.isfile(path):
            return path
    return None


def convert_xex_to_exe(xex_path, exe_path, xextool_path):
    """Run xextool to decrypt/decompress default.xex into default.exe (base PE image)."""
    print(f"[3/4] Converting default.xex -> default.exe using {xextool_path} ...")
    cmd = [xextool_path, "-e", "u", "-c", "u", "-b", exe_path, xex_path]
    proc = subprocess.run(cmd, capture_output=True, text=True)
    if proc.returncode != 0 or not os.path.isfile(exe_path) or os.path.getsize(exe_path) < 1024:
        print(proc.stdout)
        print(proc.stderr, file=sys.stderr)
        raise SystemExit(f"error: xextool failed (exit code {proc.returncode})")
    print(f"      wrote {exe_path} ({os.path.getsize(exe_path):,} bytes)")


def verify_output(out_dir):
    index_path = os.path.join(out_dir, "p4au.index")
    exe_path = os.path.join(out_dir, "default.exe")
    assets_dir = os.path.join(out_dir, "assets")
    saves_dir = os.path.join(out_dir, "saves")

    ok = True
    print("\n=== Verification Summary ===")
    for label, path, is_dir in (
        ("p4au.index", index_path, False),
        ("default.exe", exe_path, False),
        ("assets/", assets_dir, True),
        ("saves/", saves_dir, True),
    ):
        exists = os.path.isdir(path) if is_dir else os.path.isfile(path)
        if not exists:
            print(f"  [MISSING] {label}")
            ok = False
        elif is_dir:
            count = sum(len(files) for _, _, files in os.walk(path))
            print(f"  [OK]      {label} ({count:,} files)")
        else:
            print(f"  [OK]      {label} ({os.path.getsize(path):,} bytes)")

    if ok:
        print(f"\nReady! Copy the entire '{out_dir}' folder to: ux0:data/p4u/")
    else:
        print("\nSome required files are missing. See messages above.", file=sys.stderr)
    return ok


def main():
    ap = argparse.ArgumentParser(
        description="Prepare ux0:data/p4u/ from a legally dumped Persona 4 Arena Ultimax Xbox 360 ISO."
    )
    ap.add_argument("iso", nargs="?", help="Path to Xbox 360 ISO (raw disc or trimmed XISO)")
    ap.add_argument("-o", "--out", default="out/p4u", help="Output directory (default: out/p4u)")
    ap.add_argument("--xextool", default=None, help="Path to xextool / XexTool.exe")
    ap.add_argument("--skip-assets", action="store_true", help="Skip extracting assets/ (index + xex only)")
    ap.add_argument("--verify-only", action="store_true", help="Only verify the existing output directory")
    args = ap.parse_args()

    out_dir = os.path.abspath(args.out)
    if args.verify_only:
        sys.exit(0 if verify_output(out_dir) else 1)
    if not args.iso:
        ap.error("ISO path is required (or pass --verify-only)")
    if not os.path.isfile(args.iso):
        raise SystemExit(f"error: ISO not found: {args.iso}")

    os.makedirs(out_dir, exist_ok=True)
    assets_dir = os.path.join(out_dir, "assets")
    saves_dir = os.path.join(out_dir, "saves")
    os.makedirs(assets_dir, exist_ok=True)
    os.makedirs(saves_dir, exist_ok=True)

    index_path = os.path.join(out_dir, "p4au.index")
    xex_tmp = os.path.join(out_dir, "default.xex")
    exe_path = os.path.join(out_dir, "default.exe")

    with open(args.iso, "rb") as f:
        vol = xdvdfs.find_volume(f)
        print(f"Detected XDVDFS volume at base offset 0x{vol.base:X}")

        # 1. Write p4au.index
        print(f"[1/4] Writing {index_path} ...")
        image_size = os.fstat(f.fileno()).st_size
        f.seek(vol.base + 0x10000)
        descriptor = f.read(64).hex()
        entries = list(vol.walk())
        with open(index_path, "w", encoding="utf-8", newline="\n") as out:
            out.write(f"XDVDFS1\t{image_size}\t{vol.base}\t{descriptor}\n")
            for path, sector, size, is_dir in entries:
                kind = "D" if is_dir else "F"
                offset = vol.base + sector * xdvdfs.SECTOR
                out.write(f"{kind}\t{offset}\t{size}\t{path}\n")
        print(f"      indexed {len(entries):,} entries")

        # 2. Extract default.xex and (optionally) all assets
        xex_entry = None
        files = [(p, s, sz) for p, s, sz, is_dir in entries if not is_dir]
        for p, s, sz in files:
            if p.lower() == "default.xex":
                xex_entry = (p, s, sz)
                break

        if not args.skip_assets:
            print(f"[2/4] Extracting {len(files):,} file(s) -> {assets_dir} ...")
            total_bytes = 0
            for idx, (path, sector, size) in enumerate(files, 1):
                dst = os.path.join(assets_dir, *path.split("/"))
                stream_file(vol, sector, size, dst)
                total_bytes += size
                if idx % 250 == 0 or idx == len(files):
                    print(f"      [{idx:,}/{len(files):,}] {total_bytes / (1024 * 1024):.1f} MiB extracted")
        else:
            print("[2/4] Skipping assets/ extraction (--skip-assets)")

        if xex_entry is None:
            raise SystemExit("error: default.xex not found in ISO")
        stream_file(vol, xex_entry[1], xex_entry[2], xex_tmp)

    # 3. Convert default.xex -> default.exe via xextool (if available)
    xextool = find_xextool(args.xextool)
    if xextool:
        convert_xex_to_exe(xex_tmp, exe_path, xextool)
        # Clean up temporary default.xex after successful conversion
        try:
            os.remove(xex_tmp)
        except OSError:
            pass
    else:
        print("[3/4] xextool not found on PATH.")
        print(f"      Extracted raw default.xex to: {xex_tmp}")
        print("      Run manually to create default.exe:")
        print(f'        xextool -e u -c u -b "{exe_path}" "{xex_tmp}"')

    # 4. Verify
    print("[4/4] Verifying output folder ...")
    verify_output(out_dir)


if __name__ == "__main__":
    main()
