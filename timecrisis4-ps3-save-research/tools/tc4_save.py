#!/usr/bin/env python3
"""Time Crisis 4 (PS3) SYS-DATA viewer / unlocker. Works on DECRYPTED files only.

  python3 tc4_save.py info   SYS-DATA
  python3 tc4_save.py unlock SYS-DATA out      # Arcade Ver. only
"""
import struct
import sys

ARCADE, ORIGINAL = "Time Crisis 4 Arcade Ver.", "Time Crisis 4 (2007)"
# version word -> (name, payload size, offset of the packed flag word)
LAYOUTS = {
    0x20100624: (ARCADE, 235248, 0x34C),
    0x20070801: (ORIGINAL, 718092, 0x57560),
}
# name: (shift, width, unlocked value)
FIELDS = {
    "handgun_infinite": (30, 1, 1),
    "special_infinite": (29, 1, 1),
    "continues": (24, 5, 10),
    "max_life": (20, 4, 9),
    "max_stage": (18, 2, 3),
}


def load(path):
    with open(path, "rb") as f:
        data = f.read()
    version = struct.unpack(">I", data[:4])[0] if len(data) >= 4 else None
    if version not in LAYOUTS:
        sys.exit("Not a decrypted Time Crisis 4 SYS-DATA (still encrypted?)")
    name, size, off = LAYOUTS[version]
    # Decrypted PS3 files may keep up to 15 bytes of AES padding.
    if not size <= len(data) < size + 16:
        sys.exit(f"Unexpected size {len(data)}, expected {size}")
    return data, name, off


def show(data, name, off):
    word = struct.unpack(">I", data[off:off + 4])[0]
    print(f"{name}  flags @0x{off:X} = 0x{word:08X}")
    for key, (shift, width, _) in FIELDS.items():
        print(f"  {key:17} {word >> shift & (1 << width) - 1}")


def unlock(data, off):
    word = struct.unpack(">I", data[off:off + 4])[0]
    for shift, width, value in FIELDS.values():
        word = word & ~((1 << width) - 1 << shift) | value << shift
    return data[:off] + struct.pack(">I", word) + data[off + 4:]


def main(argv):
    if len(argv) == 3 and argv[1] == "info":
        show(*load(argv[2]))
    elif len(argv) == 4 and argv[1] == "unlock":
        data, name, off = load(argv[2])
        if name != ARCADE:
            sys.exit("unlock only supports Arcade Ver.; the 2007 layout is unverified")
        data = unlock(data, off)
        with open(argv[3], "wb") as f:
            f.write(data)
        show(data, name, off)
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main(sys.argv)
