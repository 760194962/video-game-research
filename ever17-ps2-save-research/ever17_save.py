#!/usr/bin/env python3
"""Ever17 -the out of infinity- Premium Edition (PS2, SLPM-65421) save tool.

  ever17_save.py info    SAVE
  ever17_save.py make100 SAVE OUT [--keep-saves] [--keep-time] [--import-flags]

SAVE is either a .psu export or the raw 53,248-byte BISLPM-65421 file.
See README.md for the layout. make100 output loads on a real PS2.
"""
import struct, sys

SIZE = 0xD000
SYS_SIZE = 0x5800
SLOTS = 60

N_MSG = 43821      # INIT.BIN script table, column 0 total
N_SEL = 233        # INIT.BIN script table, column 1 total
N_TITLE = 126      # save_title ids 0..125
N_EV = 251         # EV.AFS image pairs
# EV ids no story script displays / no engine path sets:
EV_UNREACHABLE = {35, 198, 199, 200, 204, 244}
# global flags set by story scripts or by the engine during normal play
FLAGS_NORMAL = [9, 10, 11, 13, 22] + list(range(32, 39)) + list(range(48, 62))
# only set when an original Ever17 (SLPS-25138) save is imported
FLAGS_IMPORT = [62, 64]

FLAG_NAMES = {
    0: 'デバッグメニュー', 1: 'パッド２使用', 2: 'メニュー追加', 3: 'タイトル表示', 4: '日付表示',
    5: '既読数表示', 6: 'レジスタ表示', 7: 'タイトルVER表示', 8: 'VMモード許可',
    9: 'アルバムモード許可', 10: 'ミュージックモード許可', 11: 'オープニングモード許可',
    12: 'アペンド出現', 13: 'クリアリスト出現', 14: 'ショートカット全出現', 15: 'アルバム全出現',
    16: 'エンディングリスト全許可', 17: 'タイトルリスト全許可', 19: 'プロローグとばす',
    20: 'タイトルチェンジ', 21: 'タイトル表示（メモ２風）', 22: '隠しミュージック許可',
    23: '内蔵アペンド出現', 48: 'つぐみグッドクリア', 49: '空グッドクリア',
    50: 'つぐみ＆空エピローグクリア', 51: 'つぐみ＆空バッドクリア', 52: '優グッドクリア',
    53: '優エピローグクリア', 54: '優バッドクリア', 55: '沙羅グッドクリア',
    56: '沙羅エピローグクリア', 57: '沙羅バッドクリア', 58: 'ココエンドクリア',
    59: 'ココ編開始', 60: 'ほくたんクリア', 61: '既読MAX', 62: '隠しミュージック許可２',
    64: '(旧作セーブ読込済)',
}
for _i in range(24, 28): FLAG_NAMES[_i] = 'おまけシナリオ%d出現' % (_i - 23)
for _i in range(28, 32): FLAG_NAMES[_i] = 'アペンドシナリオ%d出現' % (_i - 28)
for _i in range(32, 48): FLAG_NAMES[_i] = 'VMアイコン'

# file offset, size
F_FLAGS = (0x0008, 0x10)
F_EV = (0x0018, 0x80)
F_MARK = (0x0098, 0x80)
F_READ = (0x0118, 0x2000)
F_CHECK = (0x2118, 0x200)
F_SEL = (0x2318, 0x100)
F_TITLE = (0x2418, 0x40)
O_LASTSLOT = 0x246F
O_QCOUNT = 0x2472
F_QSAVE = (0x2474, 0x31B0)
O_TIME = 0x5624
O_SYSSUM = 0x57FC


def checksum(buf, n):
    words = (n + 3) >> 2
    return sum(struct.unpack('<%dI' % words, bytes(buf[:words * 4]))) & 0xFFFFFFFF


class Save:
    def __init__(self, path):
        self.raw = bytearray(open(path, 'rb').read())
        self.off = 0
        if len(self.raw) != SIZE:                      # .psu container
            n = struct.unpack_from('<I', self.raw, 4)[0]
            p = 0x200
            for _ in range(n):
                mode, _x, size = struct.unpack_from('<HHI', self.raw, p)
                name = bytes(self.raw[p + 0x40:p + 0x60]).split(b'\0')[0]
                p += 0x200
                if mode & 0x10 and not mode & 0x20:
                    if size == SIZE and name.startswith(b'BISLPM-65421'):
                        self.off = p
                    p += (size + 1023) // 1024 * 1024
            if not self.off:
                sys.exit('main save file (53,248 bytes) not found')
        self.d = bytearray(self.raw[self.off:self.off + SIZE])

    def bits(self, field):
        o, n = field
        return [i for i in range(n * 8) if self.d[o + (i >> 3)] >> (i & 7) & 1]

    def fill(self, field, bits):
        o, n = field
        self.d[o:o + n] = bytes(n)
        for b in bits:
            self.d[o + (b >> 3)] |= 1 << (b & 7)

    def fix_checksums(self):
        struct.pack_into('<I', self.d, O_SYSSUM, checksum(self.d, O_SYSSUM))
        for i in range(SLOTS):
            o = SYS_SIZE + i * 0x200
            struct.pack_into('<I', self.d, o + 0x1FC, checksum(self.d[o:o + 0x200], 0x1FC))

    def write(self, path):
        self.fix_checksums()
        self.raw[self.off:self.off + SIZE] = self.d
        open(path, 'wb').write(self.raw)


def info(s):
    ok = struct.unpack_from('<I', s.d, O_SYSSUM)[0] == checksum(s.d, O_SYSSUM)
    print('system checksum:', 'OK' if ok else 'BAD')
    read = s.bits(F_READ)
    print('messages read : %d / %d' % (len([b for b in read if b < N_MSG]), N_MSG),
          '(+%d out of range)' % len([b for b in read if b >= N_MSG]) if any(b >= N_MSG for b in read) else '')
    print('choices picked: %d / %d' % (len(s.bits(F_SEL)), N_SEL))
    print('scene titles  : %d / %d' % (len(s.bits(F_TITLE)), N_TITLE))
    ev = s.bits(F_EV)
    print('EV images seen: %d / %d   missing: %s' % (len(ev), N_EV, sorted(set(range(N_EV)) - set(ev))))
    print('album marks   : %d set' % len(s.bits(F_MARK)))
    t = struct.unpack_from('<I', s.d, O_TIME)[0]
    print('play time     : %d frames (%d:%02d:%02d)' % (t, t // 216000, t // 3600 % 60, t // 60 % 60))
    print('quick saves   : %d' % struct.unpack_from('<H', s.d, O_QCOUNT)[0])
    used = [i for i in range(SLOTS) if any(s.d[SYS_SIZE + i * 0x200:SYS_SIZE + i * 0x200 + 0x1FC])]
    print('used slots    :', used)
    print('global flags  :')
    for b in s.bits(F_FLAGS):
        print('   %3d  %s' % (b, FLAG_NAMES.get(b, '未使用')))


def make100(s, keep_saves, keep_time, import_flags):
    s.fill(F_FLAGS, FLAGS_NORMAL + (FLAGS_IMPORT if import_flags else []))
    s.fill(F_EV, set(range(N_EV)) - EV_UNREACHABLE)
    s.d[F_MARK[0]:F_MARK[0] + F_MARK[1]] = b'\xff' * F_MARK[1]     # factory default: all marked
    s.fill(F_READ, range(N_MSG))
    s.fill(F_SEL, range(N_SEL))
    s.fill(F_TITLE, range(N_TITLE))
    if not keep_time:
        struct.pack_into('<I', s.d, O_TIME, 0)
    if not keep_saves:
        s.d[O_LASTSLOT] = 0
        struct.pack_into('<H', s.d, O_QCOUNT, 0)
        s.d[F_QSAVE[0]:F_QSAVE[0] + F_QSAVE[1]] = bytes(F_QSAVE[1])
        s.d[SYS_SIZE:] = bytes(SIZE - SYS_SIZE)


def main(a):
    if len(a) >= 2 and a[0] == 'info':
        info(Save(a[1]))
    elif len(a) >= 3 and a[0] == 'make100':
        s = Save(a[1])
        make100(s, '--keep-saves' in a, '--keep-time' in a, '--import-flags' in a)
        s.write(a[2])
        info(Save(a[2]))
    else:
        sys.exit(__doc__)


if __name__ == '__main__':
    main(sys.argv[1:])
