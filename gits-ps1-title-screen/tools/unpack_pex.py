#!/usr/bin/env python3
"""攻殻機動隊 GHOST IN THE SHELL (PS1, SCPS-10043) - unpack compressed .PEX programs.

Runs the game's own decompressor (SCPS_100.43, 0x80021CE4) in an emulated CPU, so
it needs your own raw (2352 bytes/sector) disc image. Requires: pip install unicorn

    python unpack_pex.py game.bin ROOT/TITLE.PEX TITLE.exe
    python unpack_pex.py game.bin --list
"""
import argparse
import struct

from unicorn import UC_ARCH_MIPS, UC_MODE_LITTLE_ENDIAN, UC_MODE_MIPS32, Uc
from unicorn.mips_const import UC_MIPS_REG_4, UC_MIPS_REG_5, UC_MIPS_REG_29, UC_MIPS_REG_31

BOOT, DECOMPRESS, STOP, PACKED = "SCPS_100.43", 0x80021CE4, 0x80700000, 0x400000


class Disc:
    def __init__(self, path):
        self.f = open(path, "rb")
        pvd = self.read(16, 2048)
        if pvd[1:6] != b"CD001":
            raise SystemExit("not a raw 2352-byte/sector PS1 image")
        self.files = {}
        self._walk(*struct.unpack_from("<I4xI", pvd, 158), "")

    def read(self, lba, size):
        out = b""
        for i in range((size + 2047) // 2048):
            self.f.seek((lba + i) * 2352)
            out += self.f.read(2352)[24:2072]
        return out[:size]

    def _walk(self, lba, size, path):
        d, o = self.read(lba, size), 0
        while o < len(d):
            n = d[o]
            if not n:
                o = (o // 2048 + 1) * 2048
                continue
            l, s = struct.unpack_from("<I4xI", d, o + 2)
            name = d[o + 33:o + 33 + d[o + 32]]
            if name not in (b"\0", b"\1"):
                full = path + name.decode("latin1").split(";")[0]
                if d[o + 25] & 2:
                    self._walk(l, s, full + "/")
                else:
                    self.files[full] = (l, s)
            o += n


def unpack(disc, name):
    boot, pex = disc.read(*disc.files[BOOT]), disc.read(*disc.files[name])
    if pex[:8] != b"PS-X EXE":
        raise SystemExit("not a PS-X EXE")
    base, size = struct.unpack_from("<II", pex, 0x18)
    uc = Uc(UC_ARCH_MIPS, UC_MODE_MIPS32 + UC_MODE_LITTLE_ENDIAN)
    uc.mem_map(0, 0x800000)
    uc.mem_write(0x18000, boot[2048:])
    uc.mem_write(PACKED, pex[2048:])
    for reg, val in ((UC_MIPS_REG_4, 0x80000000 | PACKED), (UC_MIPS_REG_5, base),
                     (UC_MIPS_REG_29, 0x807FF000), (UC_MIPS_REG_31, STOP)):
        uc.reg_write(reg, val)
    uc.emu_start(DECOMPRESS, STOP)
    return pex[:2048] + bytes(uc.mem_read(base & 0xFFFFFF, size)), base, size


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("image")
    ap.add_argument("name", nargs="?")
    ap.add_argument("out", nargs="?")
    ap.add_argument("--list", action="store_true")
    a = ap.parse_args()
    disc = Disc(a.image)
    if a.list or not (a.name and a.out):
        for k, v in disc.files.items():
            print(f"{v[1]:>10}  {k}")
    else:
        data, base, size = unpack(disc, a.name)
        open(a.out, "wb").write(data)
        print(f"{a.name}: load 0x{base:08X}, 0x{size:X} bytes -> {a.out}")
