#!/usr/bin/env python3
"""Red Ninja: Kekka no Mai (PS2, SLPM-65945) uncensor / camera patcher.

usage: python rn_patch.py IN.iso OUT.iso [--us US.iso|US.zip] [--menu]

  (always)  restore dismemberment, overseas neck-kill mix, flip camera left/right
  --us      also replace animation en00_m127 with the one from YOUR OWN US disc
  --menu    add "left/right inversion" and "camera sensitivity" to the options menu
            (Chinese fan-translated ISO only; needs: pip install zopfli)

IN.iso is never modified. No game data is included in this file.
"""
import argparse, base64, hashlib, os, shutil, struct, sys, zipfile, zlib

ELF_DELTA = 0xFF000                 # EE address - ELF file offset
BASE_PATCH = [                      # address, original word, new word
    (0x23B330, 0x1440003B, 0x00000000),   # can-dismember: drop "region is 2 or 3 -> no"
    (0x23A084, 0x14500012, 0x10000012),   # neck kills: take the overseas random pick
    (0x16F2A0, 0x3C013851, 0x3C01B851),   # third-person yaw: +5e-5 -> -5e-5
]
M127_JP = '8eb4e212aacca7d393bb5e17eff50be3'
M127_US = 'dad485a933e30ecb59e668818d909d2e'

# --- menu: code/data placed over the unused debug page "MODEL TEST" (0x366DA0).
# Source: menu_source.py. Hooks are address, original word (after BASE_PATCH), new word.
BLOB_ADDR, BLOB_OLD_MD5 = 0x366DA0, '7974d9a765c8b048f13d185ef543174f'
BLOB = bytes.fromhex(
    '0800e0030000000000000000000000000000704100002543000000000000000000000c42000057430000000000000000'
    '00000c420080844300000000000000000000484200809d430000000000000000cdcccc3e3333333f0000803f3333b33f'
    '6666e63f0000000000000000000000000000a043000080420000b6430000a84200008743000028430000004300006243'
    '00000043000087430000a0430000c0420000d0430000a8420000a0430000b442000040430000ec42000034430000a043'
    '00007042000000430000f0420000964300008743000000000000000000000000000070420000c0420000f04200009643'
    '000087430000000000000000000000000000a043000000430000ac43000099430000a0430000b843000000430000c443'
    '0000a5430000a0430000ac43000000430000b843000099430000a0430000b843000000430000c4430000a5430000a043'
    '0000d043000000430000dc43000099430000a0430000dc43000000430000e8430000a5430000a0430000ac4300000043'
    '0000b843000099430000a0430000c443000000430000d0430000a5430000a0430000a043000000430000ac4300009943'
    '0000a0430000c443000000430000d0430000a5430000a04300000000000000000100012403006114000000005f020f08'
    '0000000002111000251050000c004230190040100070043cf83f848c020001240500611400000000350d839001006338'
    '0e000010350d83a0360d8380040042300600401000000000ffff61280a002014ffff632405000010360d83a002006128'
    '0500201001006324360d83a025200000f868040c0100052478020f080000000025a0e003000000c6040001c6080002c6'
    '0c0003c6100004c60042013c002881448000a0e78400a1e78800a2e7800905468c00a6e79000a3e79400a4e781110046'
    '803103469800a6e7802105469c00a6e7803f013ca000a1afa400a1afa800a1afb000a1afb400a0af01000124b800a1af'
    '5000013cd411218cac00a1af1800648e8000a5279000a627a000a72782310f0c25400000ffff3126daff201e14001026'
    '08008002000000003600103c106e1026009c0d0c040011240070023cf83f428c350d43903600103c606e102603006010'
    '000000003600103c806e1026009c0d0c010011240070023cf83f428c360d43800200632440110300c018030021186200'
    '3600103ca06e102621800302009c0d0c02001124006080440100042448040f08000000000070033cf83f638c360d6380'
    '801803003600013c21082300f86d20c442ad004682b500465000a38fccb90508000000000070013cf83f218c350d2190'
    '0200201051b8013c5138013c17b7213400608144abbc050800000000'
)
HOOKS = [
    (0x3C0878, 0x24020001, 0x24020003),
    (0x3C08A0, 0x28430002, 0x28430004),
    (0x3C0974, 0x1462001A, 0x080D9BDC),
    (0x3C0A4C, 0x3C060068, 0x3C060036),
    (0x3C0A54, 0x24C6E3B0, 0x24C66DB0),
    (0x3C1118, 0x44806000, 0x080D9C2A),
    (0x3C111C, 0x24040001, 0x00000000),
    (0x16E728, 0x8FA30050, 0x080D9C49),
    (0x16F2A0, 0x3C01B851, 0x080D9C55),
    (0x16F2A4, 0x3421B717, 0x00000000),
    (0x3C0988, 0x8C850D34, 0x90850D34),
    (0x3C09CC, 0x8C430D34, 0x90430D34),
    (0x3C0F6C, 0x8C430D34, 0x90430D34),
    (0x16E71C, 0x8C430D34, 0x90430D34),
    (0x16FFCC, 0x8C620D34, 0x90620D34),
    (0x3C099C, 0xAC830D34, 0xA0830D34),
    (0x3C09C0, 0xAC400D34, 0xA0400D34),
]
# 170x96 4-bit glyphs, drawn from the OFL font "Ma Shan Zheng", placed at (320, 64)
GLYPHS = base64.b64decode(
    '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'
)


def die(msg):
    sys.exit('error: ' + msg)


def iso_files(f):
    """{'/NAME': (byte offset, size)} of an ISO9660 image."""
    f.seek(16 * 2048)
    v = f.read(2048)
    if v[1:6] != b'CD001':
        die('not an ISO9660 image')
    out = {}

    def walk(lba, size, path):
        f.seek(lba * 2048)
        d, i = f.read(size), 0
        while i < size:
            n = d[i]
            if not n:
                i = (i // 2048 + 1) * 2048
                continue
            a, s = struct.unpack_from('<I', d, i + 2)[0], struct.unpack_from('<I', d, i + 10)[0]
            name = d[i + 33:i + 33 + d[i + 32]]
            if name not in (b'\0', b'\1'):
                p = path + '/' + name.decode('latin1').split(';')[0]
                if d[i + 25] & 2:
                    walk(a, s, p)
                else:
                    out[p] = (a * 2048, s)
            i += n

    walk(*struct.unpack_from('<I', v, 158), *struct.unpack_from('<I', v, 166), '')
    return out


class Rbb:
    """RES.RBB: SBRIDX (offset, size|compressed<<31), TYPE, EXIX, then data at the next 2 KiB."""

    def __init__(self, f, off):
        self.f = f
        f.seek(off)
        h = f.read(0x40000)
        i = h.find(b'SBRIDX')
        if i < 0:
            die('RES.RBB index not found')
        self.n = struct.unpack_from('<I', h, i + 6)[0] // 8
        self.tab = off + i + 10
        self.idx = [struct.unpack_from('<II', h, i + 10 + 8 * k) for k in range(self.n)]
        p = i + 10 + 8 * self.n
        for tag in (b'TYPE', b'EXIX'):
            if h[p:p + 4] != tag:
                die('unexpected RES.RBB layout')
            p += 8 + struct.unpack_from('<I', h, p + 4)[0]
        self.data = off + (p + 2047) // 2048 * 2048

    def read(self, k):
        o, s = self.idx[k]
        self.f.seek(self.data + o)
        d = self.f.read(s & 0x7FFFFFFF)
        return zlib.decompress(d) if s >> 31 else d


def m127_from(path):
    """en00_m127 (entry 1330) from the user's own US disc image, .iso or .zip."""
    if zipfile.is_zipfile(path):
        z = zipfile.ZipFile(path)
        f = z.open(max(z.infolist(), key=lambda i: i.file_size))
    else:
        f = open(path, 'rb')
    with f:
        t = iso_files(f)
        if '/SLUS_207.14' not in t:
            die('--us is not SLUS-20714')
        d = Rbb(f, t['/RES.RBB'][0]).read(1330)
    if hashlib.md5(d).hexdigest() != M127_US:
        die('unexpected en00_m127 in the US disc')
    return d


# --- text.qtx: 512x256 PSMT4, uploaded as 64x256 PSMCT32, pixels at 0x200 ---
B32 = ((0, 1, 4, 5, 16, 17, 20, 21), (2, 3, 6, 7, 18, 19, 22, 23),
       (8, 9, 12, 13, 24, 25, 28, 29), (10, 11, 14, 15, 26, 27, 30, 31))
C32 = ((0, 1, 4, 5, 8, 9, 12, 13), (2, 3, 6, 7, 10, 11, 14, 15))
B4 = ((0, 2, 8, 10), (1, 3, 9, 11), (4, 6, 12, 14), (5, 7, 13, 15),
      (16, 18, 24, 26), (17, 19, 25, 27), (20, 22, 28, 30), (21, 23, 29, 31))
C4 = [[row[x % 8] + x // 8 * 2 for x in range(32)] for row in (
    (0, 8, 32, 40, 64, 72, 96, 104), (16, 24, 48, 56, 80, 88, 112, 120),
    (65, 73, 97, 105, 1, 9, 33, 41), (81, 89, 113, 121, 17, 25, 49, 57))]


def put_glyphs(tex):
    d = bytearray(tex)
    word = {}
    for y in range(256):
        for x in range(64):
            word[y // 32 * 2048 + B32[y % 32 // 8][x // 8] * 64 + y % 8 // 2 * 16 + C32[y % 2][x % 8]] = y * 64 + x
    g = zlib.decompress(GLYPHS)
    for gy in range(96):
        for gx in range(170):
            x, y = gx + 320, gy + 64
            c, bx = y % 16 // 4, x % 32
            if c & 1:
                bx ^= 4
            a = ((y // 128 * 4 + x // 128) * 2048 + B4[y % 128 // 16][x % 128 // 32] * 64) * 8 + C4[y % 4][bx] + c * 128
            nib = word[a // 8] * 8 + a % 8
            p = 0x200 + nib // 2
            v = g[gy * 170 + gx]
            d[p] = (d[p] & 0x0F) | v << 4 if nib & 1 else (d[p] & 0xF0) | v
    return bytes(d)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('src')
    ap.add_argument('dst')
    ap.add_argument('--us', metavar='ISO')
    ap.add_argument('--menu', action='store_true')
    a = ap.parse_args()
    if os.path.exists(a.dst):
        die('output already exists: ' + a.dst)
    writes = []                     # (file offset, bytes): everything is checked before copying
    with open(a.src, 'rb') as f:
        t = iso_files(f)
        if '/SLPM_659.45' not in t:
            die('not SLPM-65945')
        elf, elf_size = t['/SLPM_659.45']
        rbb = Rbb(f, t['/RES.RBB'][0])

        def words(table, base=None):
            for v, old, new in table:
                f.seek(elf + v - ELF_DELTA)
                cur = (base or {}).get(v, struct.unpack('<I', f.read(4))[0])
                if cur != old:
                    die('0x%06X is %08X, expected %08X (already patched?)' % (v, cur, old))
                writes.append((elf + v - ELF_DELTA, struct.pack('<I', new)))

        words(BASE_PATCH)
        if a.us:
            old, new = rbb.read(1372), m127_from(a.us)
            if hashlib.md5(old).hexdigest() != M127_JP:
                die('unexpected en00_m127 in the input')
            writes.append((rbb.data + rbb.idx[1372][0], new + bytes(len(old) - len(new))))
        if a.menu:
            try:
                import zopfli.zlib
            except ImportError:
                die('--menu needs: pip install zopfli')
            off, size = rbb.idx[45]
            tex = rbb.read(45)
            if b'text.qtx' not in tex[:0x100] or hashlib.md5(tex).hexdigest() != 'ac45fc49c5b3153abec0cd05bc42901d':
                die('--menu only supports the Chinese fan-translated ISO')
            z = zopfli.zlib.compress(put_glyphs(tex), numiterations=60)
            room = size & 0x7FFFFFFF
            if len(z) > room:
                die('texture does not fit')
            f.seek(elf + BLOB_ADDR - ELF_DELTA)
            if hashlib.md5(f.read(len(BLOB))).hexdigest() != BLOB_OLD_MD5:
                die('debug page differs')
            writes.append((elf + BLOB_ADDR - ELF_DELTA, BLOB))
            words(HOOKS, {v: new for v, _, new in BASE_PATCH})
            writes.append((rbb.data + off, z + bytes(room - len(z))))
            writes.append((rbb.tab + 45 * 8 + 4, struct.pack('<I', 1 << 31 | len(z))))
    print('copying...')
    shutil.copyfile(a.src, a.dst)
    with open(a.dst, 'r+b') as f:
        for o, d in writes:
            f.seek(o)
            f.write(d)
        f.seek(elf)
        crc = 0
        for w in struct.unpack('<%dI' % (elf_size // 4), f.read(elf_size // 4 * 4)):
            crc ^= w
    print('done: %s\nPCSX2 CRC: %08X' % (a.dst, crc))


if __name__ == '__main__':
    main()
