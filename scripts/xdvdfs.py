#!/usr/bin/env python3
"""
xdvdfs.py -- minimal, dependency-free Xbox 360 XDVDFS (XISO) reader.

Why this exists: before XenonRecomp can do anything you need default.xex out of
the disc image, and the image may be a *raw* 360 disc (video partition first,
game partition at 0xFD90000) or a trimmed XISO (game partition at 0).  This
tool finds the volume descriptor, walks the directory B-tree and extracts
files by path.

Usage:
  python xdvdfs.py list   image.iso
  python xdvdfs.py tree   image.iso
  python xdvdfs.py info   image.iso
  python xdvdfs.py index  image.iso -o work/iso/p4au.index
  python xdvdfs.py extract image.iso default.xex -o out/
  python xdvdfs.py extract image.iso --all -o out/

Layout (all little-endian):
  volume descriptor @ partition + 0x10000 (sector 32)
    0x00 char[20] "MICROSOFT*XBOX*MEDIA"
    0x14 u32      root directory table sector
    0x18 u32      root directory table size (bytes)
    0x1C u64      volume timestamp (FILETIME)
    0x24 u32      unused
    0x28 char[20] magic again
  dir entry:
    0x00 u16 left   (offset/4 from start of *this* directory table)
    0x02 u16 right  (same units)
    0x04 u32 start sector
    0x08 u32 file size
    0x0C u8  attributes (0x10 = directory)
    0x0D u8  name length
    0x0E char[] name, entry padded to 4 bytes
"""

import argparse
import os
import struct
import sys

SECTOR = 2048
VD_MAGIC = b"MICROSOFT*XBOX*MEDIA"
# Raw 360 disc: game partition starts 0xFD90000 bytes in (32456 sectors).
PARTITION_CANDIDATES = (0xFD90000, 0x0, 0x18300000)


def _u16(b, o):
    return struct.unpack_from("<H", b, o)[0]


def _u32(b, o):
    return struct.unpack_from("<I", b, o)[0]


class Volume:
    def __init__(self, f, base):
        self.f = f
        self.base = base
        f.seek(base + 0x10000)
        vd = f.read(0x800)
        if vd[:20] != VD_MAGIC:
            raise ValueError("no XDVDFS volume descriptor at 0x%X" % (base + 0x10000))
        self.root_sector = _u32(vd, 0x14)
        self.root_size = _u32(vd, 0x18)
        self.timestamp = struct.unpack_from("<Q", vd, 0x1C)[0]

    def read_dir(self, sector, size):
        self.f.seek(self.base + sector * SECTOR)
        return self.f.read(size)

    def entries(self, sector, size):
        """Yield (name, sector, size, is_dir) for one directory table."""
        table = self.read_dir(sector, size)
        seen = set()
        # Root entry always at offset 0; walk left/right B-tree pointers.
        stack = [0]
        while stack:
            off = stack.pop()
            if off in seen or off + 0x0E > len(table):
                continue
            seen.add(off)
            left, right = _u16(table, off), _u16(table, off + 2)
            start = _u32(table, off + 4)
            fsize = _u32(table, off + 8)
            attr = table[off + 0x0C]
            nlen = table[off + 0x0D]
            if off == 0 and nlen == 0:
                name = ""
            else:
                name = table[off + 0x0E: off + 0x0E + nlen].decode(
                    "latin-1", "replace")
            if name:
                yield name, start, fsize, bool(attr & 0x10)
            # left/right are 4-byte units *absolute* from the start of the
            # directory table (not relative to this entry).  0 = NULL.
            if left:
                stack.append(left * 4)
            if right:
                stack.append(right * 4)

    def walk(self, sector=None, size=None, prefix=""):
        if sector is None:
            sector, size = self.root_sector, self.root_size
        for name, start, fsize, is_dir in self.entries(sector, size):
            path = prefix + name
            yield path, start, fsize, is_dir
            if is_dir:
                for item in self.walk(start, fsize, path + "/"):
                    yield item

    def read_file(self, sector, size):
        self.f.seek(self.base + sector * SECTOR)
        return self.f.read(size)


def find_volume(f):
    f.seek(0, os.SEEK_END)
    total = f.tell()
    for base in PARTITION_CANDIDATES:
        if base + 0x10000 + 0x800 > total:
            continue
        try:
            return Volume(f, base)
        except ValueError:
            pass
    # Last resort: 2048-aligned scan of the first 256 MiB.
    for base in range(0, min(total, 0x10000000), SECTOR):
        f.seek(base + 0x10000)
        if f.read(20) == VD_MAGIC:
            return Volume(f, base)
    raise SystemExit("not an XDVDFS image (or an unsupported Xbox 1 / PS3 ISO)")


def cmd_info(v, args):
    print("volume base        : 0x%X" % v.base)
    print("root dir sector    : %d (0x%X)" % (v.root_sector, v.root_sector))
    print("root dir size      : %d" % v.root_size)
    print()
    for path, sector, size, is_dir in v.walk():
        if path.lower() in ("default.xex", "default.xbe"):
            print("boot executable    : %s  %d bytes (0x%X)" % (path, size, size))
            off = v.base + sector * SECTOR
            v.f.seek(off)
            magic = v.f.read(4)
            print("  magic            : %r" % magic)
            if magic == b"XEX2":
                d = v.read_file(sector, min(size, 0x10000))
                # NOTE: XEX2 headers are BIG-endian; the embedded PE is LE.
                mod_flags, pe_off, _rsv, sec_off, hcount = struct.unpack_from(
                    ">IIIII", d, 0x04)
                print("  module flags     : 0x%08X" % mod_flags)
                print("  PE image offset  : 0x%X" % pe_off)
                print("  security offset  : 0x%X" % sec_off)
                print("  optional headers : %d" % hcount)
                KNOWN = {
                    0x00000201: "execution_info",
                    0x00000301: "game_ratings",
                    0x00000401: "image_flags",
                    0x00000501: "base_file",
                    0x00010101: "entry_point",
                    0x00010201: "tls_info",
                    0x00010301: "default_stack_size",
                    0x00020001: "system_flags",
                    0x00030001: "file_format_info",
                    0x0003FF01: "??",
                }
                for i in range(hcount):
                    k, val = struct.unpack_from(">II", d, 0x18 + i * 8)
                    tag = KNOWN.get(k, "")
                    if (k & 0xFF) == 0x01:
                        tag += "  [->0x%X]" % val
                    print("    hdr 0x%08X = 0x%08X  %s" % (k, val, tag))
                if d[pe_off:pe_off + 2] == b"MZ":
                    print("  embedded PE at 0x%X (little-endian) -- parse sections for VAs"
                          % pe_off)



def cmd_list(v, args):
    for path, sector, size, is_dir in v.walk():
        if is_dir:
            print("%10s  %s/" % ("<DIR>", path))
        else:
            print("%10d  %s" % (size, path))


def cmd_index(v, args):
    """Write ISO offsets for the recon runtime without copying file data."""
    if os.path.exists(args.out) and os.path.samefile(v.f.name, args.out):
        raise SystemExit("the index output must differ from the ISO")
    image_size = os.fstat(v.f.fileno()).st_size
    v.f.seek(v.base + 0x10000)
    descriptor = v.f.read(64).hex()
    with open(args.out, "w", encoding="utf-8", newline="\n") as out:
        out.write(f"XDVDFS1\t{image_size}\t{v.base}\t{descriptor}\n")
        for path, sector, size, is_dir in v.walk():
            kind = "D" if is_dir else "F"
            offset = v.base + sector * SECTOR
            out.write(f"{kind}\t{offset}\t{size}\t{path}\n")


def cmd_extract(v, args):
    os.makedirs(args.out, exist_ok=True)
    targets = [t.replace("\\", "/") for t in (args.paths or [])]
    wanted_all = args.all
    if not wanted_all and not targets:
        raise SystemExit("give at least one path or --all")
    n = 0
    for path, sector, size, is_dir in v.walk():
        if is_dir:
            continue
        if not wanted_all:
            low = path.lower()
            if not any(low == t.lower() or low.startswith(t.lower()) for t in targets):
                continue
        dst = os.path.join(args.out, *path.split("/"))
        os.makedirs(os.path.dirname(dst) or ".", exist_ok=True)
        with open(dst, "wb") as g:
            g.write(v.read_file(sector, size))
        print("  %10d  %s" % (size, path))
        n += 1
    print("extracted %d file(s) -> %s" % (n, args.out))


def main():
    try:
        sys.stdout.reconfigure(errors="replace")
    except Exception:
        pass
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    for name in ("list", "tree", "info"):
        sub.add_parser(name).add_argument("iso")
    index = sub.add_parser("index", help="write the recon ISO offset index")
    index.add_argument("iso")
    index.add_argument("-o", "--out", required=True)
    ex = sub.add_parser("extract")
    ex.add_argument("iso")
    ex.add_argument("paths", nargs="*")
    ex.add_argument("--all", action="store_true")
    ex.add_argument("-o", "--out", default="iso_root")
    # top-level parse so `xdvdfs.py image.iso` also works
    if len(sys.argv) > 1 and sys.argv[1] not in ("list", "tree", "info", "extract", "index"):
        sys.argv.insert(1, "list")
    args = ap.parse_args()

    with open(args.iso, "rb") as f:
        v = find_volume(f)
        {"list": cmd_list, "tree": cmd_list, "info": cmd_info,
         "extract": cmd_extract, "index": cmd_index}[args.cmd](v, args)


if __name__ == "__main__":
    main()
