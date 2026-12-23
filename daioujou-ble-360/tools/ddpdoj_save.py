#!/usr/bin/env python3
"""DoDonPachi Dai-Ou-Jou Black Label EXTRA (Xbox 360, 465607D2) - DON.sav viewer / unlocker.

Usage:
    ddpdoj_save.py info   DON.sav
    ddpdoj_save.py unlock SRC DST      # set the flag the hidden command writes (0x1010 = 1)
    ddpdoj_save.py dbg    SRC DST      # fill the WL and BL rankings with DBG (then enter the command in game)

Close the game first: it writes its in-memory copy back on every autosave.
The file has no checksum. Offsets are explained in ../README.md.
"""
import struct
import sys

SIZE = 0x6000
CHARS = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ.'
# (label, names offset, scores offset)
RANKINGS = [('White Label', 0x9C, 0xD8), ('Black Label', 0x464, 0x4A0),
            ('X MODE (1)', 0x834, 0x870), ('X MODE (2)', 0xC04, 0xC40)]
COUNTERS = [(0xFE8, 'stars'), (0xFEC, 'kills'), (0xFF0, 'hits'), (0x1000, 'plays'),
            (0x1004, 'items'), (0x1008, 'bombs'), (0x100C, 'hypers')]
PLAYTIME, UNLOCK_ALL = 0xFFC, 0x1010


def u32(d, o):
    return struct.unpack_from('>I', d, o)[0]


def load(path):
    d = bytearray(open(path, 'rb').read())
    if len(d) != SIZE:
        sys.exit(f'{path}: expected {SIZE} bytes, got {len(d)}')
    return d


def name(d, o):
    # each letter is stored as index * 4 (A = 0)
    v = struct.unpack_from('>3I', d, o)
    return ''.join(CHARS[x // 4] if x % 4 == 0 and x // 4 < len(CHARS) else '?' for x in v)


def score(d, so, i):
    # 8 BCD digits, plus the overflow digits in a u16 table right after the five scores
    hi = struct.unpack_from('>H', d, so + 20 + 2 * i)[0]
    return f'{hi:X}{u32(d, so + 4 * i):08X}'.lstrip('0') or '0'


def info(d):
    t = u32(d, PLAYTIME)
    print(f'unlock-all flag : {u32(d, UNLOCK_ALL)}')
    print(f'play time       : {t // 3600}:{t // 60 % 60:02}:{t % 60:02}')
    for o, label in COUNTERS:
        print(f'{label:16}: {u32(d, o)}')
    for label, no, so in RANKINGS:
        print(label + ': ' + ', '.join(f'{name(d, no + 12 * i)} {score(d, so, i)}' for i in range(5)))


def main(a):
    if len(a) == 2 and a[0] == 'info':
        return info(load(a[1]))
    if len(a) != 3 or a[0] not in ('unlock', 'dbg'):
        sys.exit(__doc__)
    d = load(a[1])
    if a[0] == 'unlock':
        struct.pack_into('>I', d, UNLOCK_ALL, 1)
    else:
        for _, no, _ in RANKINGS[:2]:
            struct.pack_into('>15I', d, no, *[CHARS.index(c) * 4 for c in 'DBG'] * 5)
    open(a[2], 'wb').write(d)
    info(d)


if __name__ == '__main__':
    main(sys.argv[1:])
