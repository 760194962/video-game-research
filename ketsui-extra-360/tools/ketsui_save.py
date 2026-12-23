#!/usr/bin/env python3
"""Ketsui ~Kizuna Jigoku Tachi~ EXTRA (Xbox 360, 465607D1) - Save.dat viewer / unlocker.

Usage:
    ketsui_save.py info   Save.dat
    ketsui_save.py unlock SRC DST [--reset-stats]

unlock: FREE PLAY, every CONFIG EX item, every selectable stage in both modes; fixes both checksums.
--reset-stats also zeroes the counters and the play time (settings and rankings are kept).
Close the game first. Offsets are explained in ../README.md.
"""
import struct
import sys

SIZE, BODY, SUM = 0x800, 0x20, 0x238       # offsets below are relative to BODY
CREDIT, KILLS, PLAYS, GAMEOVER, STAGES, BITS, TICKS = 0x64, 0x158, 0x190, 0x1A0, 0x1A6, 0x1C4, 0x1D0
TICKS_PER_SEC = 49875000
STATS = ['kills', 'hayamawashi kills', 'chip 1', 'chip 2', 'chip 3', 'chip 4', 'chip 5', 'chips total', 'return bullets']
ITEMS = [(0, 'KETSUI BOMB'), (0x10, 'LOOP'), (0x20, 'CONTINUE AT DOOM'), (0x100, 'WAIT CONTROL'),
         (0x40, 'CHIP RANGE CONTROL'), (0x80, 'CHIP DROP CONTROL'), (0x200, 'NO BULLET')]


def checksums(d):
    """(16-bit byte sum, CRC-16 with polynomial 0x1021) over the first 0x234 bytes."""
    crc = 0
    for x in d[:0x234]:
        crc |= x
        for _ in range(8):
            crc = (crc << 1) & 0xFFFFFFFF
            if crc & 0x1000000:
                crc ^= 0x102100
    return sum(d[:0x234]) & 0xFFFF, (crc >> 8) & 0xFFFF


def load(path):
    d = bytearray(open(path, 'rb').read())
    if len(d) != SIZE or d[4:8] != b'SAVE':
        sys.exit(f'{path}: not a Ketsui EXTRA Save.dat')
    if struct.unpack_from('>HH', d, SUM) != checksums(d):
        sys.exit(f'{path}: checksum mismatch')
    return d


def info(d):
    u = lambda f, o: struct.unpack_from('>' + f, d, BODY + o)
    t = u('Q', TICKS)[0] // TICKS_PER_SEC
    credit, bits = d[BODY + CREDIT], u('H', BITS)[0]
    print(f'play time : {t // 3600}:{t // 60 % 60:02}:{t % 60:02}')
    print(f'game overs: {d[BODY + GAMEOVER]}   credits: {"FREE PLAY" if credit == 0xFF else credit}')
    print('CONFIG EX : ' + ', '.join(n for b, n in ITEMS if not b or bits & b))
    for m, label in enumerate(('arcade', 'X mode')):
        f = d[BODY + STAGES + 15 * m:][:15]
        print(f'{label:10}: loop1 {list(f[:5])} omote {list(f[5:10])} ura {list(f[10:])}')
    for label, v in zip(STATS, u('9I', KILLS)):
        print(f'{label:18}: {v}')
    print(f'{"sora-lock chips":18}: {u("I", KILLS + 0x30)[0]}')
    print('plays (arcade A/B, X A/B):', *u('4I', PLAYS))


def main(a):
    if len(a) == 2 and a[0] == 'info':
        return info(load(a[1]))
    reset = '--reset-stats' in a
    a = [x for x in a if x != '--reset-stats']
    if len(a) != 3 or a[0] != 'unlock':
        sys.exit(__doc__)
    d = load(a[1])
    if reset:
        d[BODY + KILLS:BODY + STAGES] = bytes(STAGES - KILLS)   # counters, plays, game overs, DOOM kills
        struct.pack_into('>QQ', d, BODY + 0x1C8, 0, 0)          # tick baseline and play time
    d[BODY + CREDIT] = 0xFF
    bits, = struct.unpack_from('>H', d, BODY + BITS)
    struct.pack_into('>H', d, BODY + BITS, bits | 0x3FF)
    d[BODY + STAGES:BODY + STAGES + 20] = b'\1' * 20            # arcade 3 x 5 stages, X mode 5 stages
    struct.pack_into('>HH', d, SUM, *checksums(d))
    open(a[2], 'wb').write(d)
    info(d)


if __name__ == '__main__':
    main(sys.argv[1:])
