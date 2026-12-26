#!/usr/bin/env python3
"""Spy Fiction (PS2) save tool: show info, unlock everything, convert JP -> US.

Works on .psu exports (e.g. from PCSX2 / ps2-memcard-manager / uLaunchELF).
JP: SLPS-25311, save dir BISLPS-25311Save%03d, main file 0x40960 bytes.
US: SLUS-20856, save dir BASLUS-20856sf%03d,  main file 0x40990 bytes.
The main file has no checksum.
"""
import argparse, struct, sys

JP_SIZE, US_SIZE = 0x40960, 0x40990
MIRROR = {JP_SIZE: 0x401D2, US_SIZE: 0x401E2}   # tail copy of the 128-bit collection field


def psu_main(raw):
    """Return (data_offset, size, name) of the main save file inside a .psu."""
    n = struct.unpack_from('<I', raw, 4)[0]
    dirname = raw[0x40:0x140].split(b'\0')[0].decode('latin1')
    o = 0x200
    for _ in range(n):
        mode, _, size = struct.unpack_from('<HHI', raw, o)
        name = raw[o + 0x40:o + 0x140].split(b'\0')[0].decode('latin1')
        o += 0x200
        if mode & 0x20:          # directory entry ('.' / '..')
            continue
        if name == dirname:
            return o, size, name
        o += (size + 0x3FF) // 0x400 * 0x400
    sys.exit('main save file not found in psu')


def psu_file(raw, want):
    """Return (data_offset, size) of a named file inside a .psu, or None."""
    n = struct.unpack_from('<I', raw, 4)[0]
    o = 0x200
    for _ in range(n):
        mode, _, size = struct.unpack_from('<HHI', raw, o)
        name = raw[o + 0x40:o + 0x140].split(b'\0')[0].decode('latin1')
        o += 0x200
        if mode & 0x20:
            continue
        if name.lower() == want:
            return o, size
        o += (size + 0x3FF) // 0x400 * 0x400
    return None


def copy_title(src_raw, dst_raw):
    """Copy the memory-card description (icon.sys title + line break) between saves."""
    a, b = psu_file(src_raw, 'icon.sys'), psu_file(dst_raw, 'icon.sys')
    if not a or not b:
        sys.exit('icon.sys not found')
    dst_raw[b[0] + 6:b[0] + 8] = src_raw[a[0] + 6:a[0] + 8]          # line-break position
    dst_raw[b[0] + 0xC0:b[0] + 0x104] = src_raw[a[0] + 0xC0:a[0] + 0x104]  # 68-byte SJIS title


def load(path):
    raw = bytearray(open(path, 'rb').read())
    off, size, name = psu_main(raw)
    if size not in (JP_SIZE, US_SIZE):
        sys.exit(f'{name}: unexpected size {size:#x} (not a Spy Fiction save?)')
    return raw, off, size, name


def info(data):
    region = 'JP' if len(data) == JP_SIZE else 'US'
    m = MIRROR[len(data)]
    bits = sum(bin(b).count('1') for b in data[0x10:0x20])
    print(f'region          : {region}')
    print(f'clear count     : {data[6]} (0x06, max 6)')
    print(f'stage / case    : {data[8]:#04x} / {data[9]:#04x} (0x08/0x09; 0x63 = ended)')
    print(f'cleared chars   : {data[0xA]:#04x} (0x0A, bit0/bit1)')
    print(f'bonus weapons   : {data[0xE]:#04x} (0x0E, bit0/bit1)')
    print(f'collection bits : {bits}/128 (0x10-0x1F), tail copy at {m:#x} '
          f'{"matches" if data[0x10:0x20] == data[m:m + 16] else "DIFFERS"}')


def unlock(data, clears=6):
    data[6] = min(max(data[6], clears), 6)
    data[0xA] |= 3
    data[0xE] |= 3
    data[0x10:0x20] = b'\xff' * 16
    m = MIRROR[len(data)]
    data[m:m + 16] = b'\xff' * 16


def jp_to_us(jp, us_template):
    """Map the JP struct onto the US layout; US-only fields come from the template."""
    us = bytearray(us_template)
    us[0x00:0x20] = jp[0x00:0x20]                  # header: same offsets
    us[0x30:0x40930] = jp[0x20:0x40920]            # +0x10 (US inserts 0x20-0x2F)
    us[0x40934:0x40974] = jp[0x40920:0x40960]      # +0x14 (US inserts 2 u16 at 0x40930)
    us[0x40930:0x40934] = b'\0' * 4                # two US-only counters
    us[0x40974:0x40990] = us[0x40918:0x40934]      # US-only "last stats" snapshot = current stats
    return us


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap.add_subparsers(dest='cmd', required=True)
    p = sp.add_parser('info'); p.add_argument('psu')
    p = sp.add_parser('unlock'); p.add_argument('psu'); p.add_argument('out')
    p.add_argument('--clears', type=int, default=6, help='clear count to set (1-6, default 6)')
    p = sp.add_parser('jp2us', help='convert a JP save to US (needs any US .psu as template)')
    p.add_argument('jp_psu'); p.add_argument('us_template_psu'); p.add_argument('out')
    p.add_argument('--unlock', action='store_true', help='also unlock everything')
    a = ap.parse_args()

    if a.cmd == 'info':
        raw, off, size, _ = load(a.psu); info(raw[off:off + size]); return
    if a.cmd == 'unlock':
        raw, off, size, _ = load(a.psu)
        data = bytearray(raw[off:off + size]); unlock(data, a.clears)
        raw[off:off + size] = data
    else:
        jraw, joff, jsize, _ = load(a.jp_psu)
        raw, off, size, _ = load(a.us_template_psu)
        if jsize != JP_SIZE or size != US_SIZE:
            sys.exit('jp2us needs a JP save and a US template')
        data = jp_to_us(jraw[joff:joff + jsize], raw[off:off + size])
        if a.unlock: unlock(data)
        raw[off:off + size] = data
        copy_title(jraw, raw)          # description: both versions use the same SJIS format
    open(a.out, 'wb').write(raw)
    info(raw[off:off + size])
    print(f'written {a.out}')


if __name__ == '__main__':
    main()
