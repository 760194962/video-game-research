#!/usr/bin/env python3
"""Metroid Prime 2: Echoes (GameCube) save tool: inspect, US -> JP conversion,
fill the logbook.  Needs the JSON files made by mp2_extract.py from your own discs.

  python3 mp2_save.py info    SAVE.gci --data G2ME.json
  python3 mp2_save.py us2jp   US.gci JP_TEMPLATE.gci OUT.gci --us G2ME.json --jp G2MJ.json
  python3 mp2_save.py logbook SAVE.gci OUT.gci --data G2ME.json

JP_TEMPLATE is any Japanese save of the game (its GCI header, banner/icon block
and data hash are reused).  Only one direction (US -> JP) is implemented.
"""
import argparse, json, struct, sys, zlib

BLOCK = 0x2000
SLOTS = (0x2040, 0x4040)              # two copies of the save data in the .gci
JP_HASH_OFF = 8                       # u32 in each slot header

# ------------------------------------------------------------------ bit streams
def nbits(n):
    c = 0
    while n: n >>= 1; c += 1
    return c

class BR:
    def __init__(self, data, pos=0): self.d = data; self.p = pos * 8
    def r(self, n):
        v = 0
        for _ in range(n):
            v = (v << 1) | ((self.d[self.p >> 3] >> (7 - (self.p & 7))) & 1); self.p += 1
        return v
    def find(self, tag):
        tv = int.from_bytes(tag, 'big'); save = self.p
        for p in range(self.p, len(self.d) * 8 - 31):
            self.p = p
            if self.r(32) == tv: self.p = save; return p
        raise ValueError('marker %r not found' % tag)

class BW:
    def __init__(self): self.b = []
    def w(self, v, n): self.b.extend((v >> i) & 1 for i in range(n - 1, -1, -1))
    def bytes(self, size=None):
        b = self.b + [0] * (-len(self.b) % 8)
        out = bytes(int(''.join(map(str, b[i:i + 8])), 2) for i in range(0, len(b), 8))
        if size is not None:
            assert len(out) <= size, (len(out), size); out += b'\0' * (size - len(out))
        return out

def tag(s): return int.from_bytes(s, 'big')

# ------------------------------------------------------------------ version data
class Version:
    def __init__(self, path):
        with open(path) as f: d = json.load(f)
        self.id = d['game_id']; self.W = d['worlds']; self.hints = d['hints']
        self.jp = self.id.startswith('G2MJ')
        self.optn = 0x40 if self.jp else 0x20          # JP adds a float after each slider
        self.hdr = 0x17 + 0xc0 + 4 * self.optn          # slot header + SYST + 4 option blocks
        self.file = (BLOCK - self.hdr) // 3            # three game files per slot
        self.order = sorted(self.W, key=lambda k: int(k, 16))
        sl = [(0, 0), (1, 0), (2, 0), (3, 0)]          # 4 built-in entries, then SAVW scans
        for w in self.order:
            for s in self.W[w]['scan']:
                if tuple(s) not in sl: sl.append(tuple(s))
        self.scans = sl
        self.ncine = sum(len(self.W[w]['cine']) for w in self.order)

def pair_worlds(us, jp):
    """World IDs are shared except the front-end world; pair the leftovers."""
    a = [w for w in us.order if w not in jp.W]; b = [w for w in jp.order if w not in us.W]
    assert len(a) == len(b) <= 1, (a, b)
    return dict(zip(b, a))

# ------------------------------------------------------------------ parsing
def parse_world(v, wid, data, nb):
    x = v.W[wid]; r = BR(data); o = {}
    o['a'] = r.r(32); o['b'] = r.r(32)
    o['relay'] = {k: r.r(1) for k in x['relay']}
    o['visited'] = [r.r(1) for _ in range(x['areas'])]
    o['mapped'] = [r.r(1) for _ in range(x['areas'])]
    o['door'] = {k: r.r(1) for k in x['door']}
    o['unmap'] = {k: r.r(1) for k in x['unmap']}
    o['flag'] = r.r(1)
    total = r.r(10); assert total == sum(len(a) - 1 for a in x['layers']), (wid, total)
    o['layers'] = [[None] + [r.r(1) for _ in range(len(a) - 1)] for a in x['layers']]
    assert r.p == nb, (wid, r.p, nb)
    return o

def parse_game(v, G):
    """Returns field dict plus bit positions needed for in-place edits."""
    r = BR(G); o = {}
    assert r.r(32) == tag(b'GMST')
    o['head'] = [r.r(32)] + [r.r(1) for _ in range(3)] + [r.r(32) for _ in range(3)]
    o['players'] = []
    for _ in range(4):
        p = {'plst': [r.r(n) for n in (32, 32, 32, 3, 2, 3, 3, 2)]}
        assert p['plst'][0] == tag(b'PLST') and r.r(32) == tag(b'PRST')
        pw = r.find(b'POWR'); p['items_pos'] = r.p
        p['items'] = [r.r(1) for _ in range(pw - r.p)]; r.r(32)
        p['scan_pos'] = r.p
        p['scans'] = {s: (r.r(1), r.r(1)) for s in v.scans}
        p['tail'] = (r.r(9), r.r(9))
        assert r.r(32) == tag(b'SCAN')
        o['players'].append(p)
    o['hints'] = {h: (r.r(2), r.r(32)) for h in v.hints}
    assert r.r(32) == tag(b'PREV')
    o['prev'] = [r.r(n) for n in (32, 1, 8, 3) + (2, 16, 16) * 4]
    q = (r.p + 7) // 8
    o['f50'] = G[q:q + 4]; q += 4
    o['envmap'] = G[q:q + 1]; q += 1                # game env-var map (1 bit, padded)
    cnt = G[q]; q += 1; o['worlds'] = {}
    for _ in range(cnt):
        wid, nb = struct.unpack('>IH', G[q:q + 6]); q += 6; n = (nb + 7) // 8
        o['worlds']['%08x' % wid] = parse_world(v, '%08x' % wid, G[q:q + n], nb); q += n
    assert G[q:q + 4] == b'GMND'
    return o

def items(p):
    """Player inventory (amount, capacity) for the fields that are saved."""
    flags = [1] * 41 + [0] + [1] * 6 + [0] * 49 + [1] * 12
    caps = (1,) * 41 + (0, 14, 10, 255, 250, 250, 255) + (2147483647,) * 4 + (1, 1, 1, 1, 2, 1, 1, 1) + \
           (2147483647,) * 4 + (999,) + (2147483647,) * 10 + (1, 1, 1, 1, 1, 9999) + (1,) * 14 + (4,) + (1,) * 13
    bits = BR(bytes(int(''.join(map(str, (p['items'] + [0] * 7)[i:i + 8])), 2) for i in range(0, len(p['items']), 8)))
    out = {}
    for i in range(109):
        if flags[i]:
            n = nbits(caps[i]); out[i] = (bits.r(n), bits.r(n))
    return out

SYS_VARS = [('AllPickupsFound', 1), ('AutoMapperPaneMode', 2), ('FreezeInstructionsFirstPerson', 2),
            ('FreezeInstructionsMorphBall', 2), ('HardModeCompleted', 1), ('IngAttachedWarningCount', 2),
            ('LogbookLegendVisible', 1), ('NormalModeCompleted', 1), ('PercentScans', 7),
            ('PowerbombPickupMessages', 1), ('SeenIntroText', 1), ('UnlockMap0', 1), ('UnlockMap1', 1)] + \
           [('UnlockMusic%d' % i, 1) for i in range(1, 7)]

def parse_syst(v, S):
    r = BR(S, 0x17); assert r.r(32) == tag(b'SYST')
    o = {'last_file': r.r(2)}
    o['cine'] = [r.r(1) for _ in range(v.ncine)]
    o['vars'] = {k: r.r(n) for k, n in SYS_VARS}
    assert r.r(32) == tag(b'SYND')
    return o

def slot_crc_ok(S): return struct.unpack('>I', S[:4])[0] == zlib.crc32(S[4:BLOCK]) ^ 0xffffffff
def fix_crc(buf, off): buf[off:off + 4] = struct.pack('>I', zlib.crc32(bytes(buf[off + 4:off + BLOCK])) ^ 0xffffffff)

def games(v, S):
    for i in range(3):
        G = S[v.hdr + i * v.file:v.hdr + (i + 1) * v.file]
        if G[:4] == b'GMST': yield i, v.hdr + i * v.file, G

# ------------------------------------------------------------------ US -> JP
OPTN_RANGES = [(2, 0), (8, 0), (60, 30), (60, 30), (20, 10), (0x69, 0), (100, 0), (255, 0), (255, 0)]
# objects that the Japanese version replaced (JP id -> US id)
RELAY_MAP = {'3bfa3eff': {0x130269: 0x13013E, 0x190225: 0x30190225}}
DOOR_MAP = {'1baa96c2': {0xA0066: 0xA00BE}}
SCAN_MAP = {(0xefd5d842, 0): (0x89e45b89, 0)}
# relays that exist only in the JP version: value used when converting
NEW_RELAY = {0x11004c: 1, 0x100a034a: 1}

class Converter:
    def __init__(self, us, jp):
        self.us, self.jp = us, jp; self.fe = pair_worlds(us, jp); self.log = []
    def note(self, *a):
        s = ' '.join(map(str, a))
        if s not in self.log: self.log.append(s)

    def syst(self, U):
        us, jp = self.us, self.jp
        r = BR(U, 0x17); w = BW()
        assert r.r(32) == tag(b'SYST'); w.w(tag(b'SYST'), 32); w.w(r.r(2), 2)
        def keys(v, fe):
            return [(('FE', i) if wd in fe else (wd, c)) for wd in v.order for i, c in enumerate(v.W[wd]['cine'])]
        vals = {k: r.r(1) for k in keys(us, set(self.fe.values()))}
        for k in keys(jp, set(self.fe)): w.w(vals.get(k, 0), 1)
        while True:                                    # system env-var map, same layout in both
            save = r.p
            if r.r(32) == tag(b'SYND'): break
            r.p = save; w.w(r.r(1), 1)
        w.w(tag(b'SYND'), 32)
        return w.bytes(0xc0)

    def optn(self, U):
        r = BR(U); w = BW()
        assert r.r(32) == tag(b'OPTN'); w.w(tag(b'OPTN'), 32)
        for i, (rng, _bias) in enumerate(OPTN_RANGES):
            v = r.r(nbits(rng)); w.w(v, nbits(rng))
            if i: w.w(struct.unpack('>I', struct.pack('>f', v / rng))[0], 32)
        for _ in range(14): w.w(r.r(1), 1)
        return w.bytes(self.jp.optn)

    def world(self, wj, wu, uo):
        xj = self.jp.W[wj]; xu = self.us.W[wu]; w = BW()
        w.w(uo['a'], 32); w.w(uo['b'], 32)
        for k in xj['relay']:
            src = RELAY_MAP.get(wj, {}).get(k, k)
            if src in uo['relay']: w.w(uo['relay'][src], 1)
            else:
                val = NEW_RELAY.get(k, 0); w.w(val, 1); self.note('world', wj, 'JP-only relay %#x ->' % k, val)
        assert xj['areas'] == xu['areas']
        for b in uo['visited'] + uo['mapped']: w.w(b, 1)
        for k in xj['door']:
            src = DOOR_MAP.get(wj, {}).get(k, k)
            w.w(uo['door'].get(src, 0), 1)
            if src not in uo['door']: self.note('world', wj, 'JP-only door %#x -> 0' % k)
        for k in xj['unmap']: w.w(uo['unmap'].get(k, 0), 1)
        w.w(uo['flag'], 1)
        w.w(sum(len(a) - 1 for a in xj['layers']), 10)
        for ai, (la, lu) in enumerate(zip(xj['layers'], xu['layers'])):
            un = [n for n, _ in lu]
            for li in range(1, len(la)):
                name, default = la[li]
                if li < len(lu) and lu[li][0] == name: val = uo['layers'][ai][li]
                elif un.count(name) == 1: val = uo['layers'][ai][un.index(name)]
                else:
                    val = default; self.note('world', wj, 'area', ai, 'JP-only layer %r -> default' % name, default)
                w.w(val, 1)
        return len(w.b), w.bytes()

    def game(self, G):
        us, jp = self.us, self.jp; o = parse_game(us, G); w = BW()
        w.w(tag(b'GMST'), 32); w.w(o['head'][0], 32)
        for b in o['head'][1:4]: w.w(b, 1)
        for x in o['head'][4:]: w.w(x, 32)
        for k, p in enumerate(o['players']):
            for val, n in zip(p['plst'], (32, 32, 32, 3, 2, 3, 3, 2)): w.w(val, n)
            w.w(tag(b'PRST'), 32)
            for b in p['items']: w.w(b, 1)
            w.w(tag(b'POWR'), 32)
            for s in jp.scans:
                x, y = p['scans'].get(SCAN_MAP.get(s, s), (0, 0)); w.w(x, 1); w.w(y, 1)
            if k == 0:
                miss = [hex(s[0]) for s in jp.scans if SCAN_MAP.get(s, s) not in p['scans']]
                gone = [hex(s[0]) for s in us.scans if s not in jp.scans and s not in SCAN_MAP.values() and p['scans'][s][0]]
                self.note('scans only in JP (set unscanned):', miss, '| scanned US-only scans dropped:', gone)
            w.w(p['tail'][0], 9); w.w(p['tail'][1], 9); w.w(tag(b'SCAN'), 32)
        for h in jp.hints:
            s, t = o['hints'][h]; w.w(s, 2); w.w(t, 32)
        self.note('US-only hints dropped:', [h for h in us.hints if h not in jp.hints])
        w.w(tag(b'PREV'), 32)
        for val, n in zip(o['prev'], (32, 1, 8, 3) + (2, 16, 16) * 4): w.w(val, n)
        out = bytearray(w.bytes()) + o['f50'] + o['envmap']
        out.append(len(jp.order))
        for wj in jp.order:
            wu = self.fe.get(wj, wj)
            n, b = self.world(wj, wu, o['worlds'][wu])
            out += struct.pack('>IH', int(wj, 16), n) + b
        out += b'GMND'
        assert len(out) <= jp.file
        return bytes(out)

    def slot(self, U, jp_hash):
        us, jp = self.us, self.jp; out = bytearray(BLOCK)
        out[4:8] = U[4:8]                              # save counter
        out[8:12] = struct.pack('>I', jp_hash)         # hash of the game's SAVW data (version check)
        out[12:23] = U[12:23]                          # u32, 3 "file used" flags, 'SAVH'
        assert U[19:23] == b'SAVH'
        out[0x17:0xd7] = self.syst(U)
        for i in range(4):
            out[0xd7 + i * jp.optn:0xd7 + (i + 1) * jp.optn] = self.optn(U[0xd7 + i * us.optn:0xd7 + (i + 1) * us.optn])
        for i, _off, G in games(us, U):
            g = self.game(G); o = jp.hdr + i * jp.file; out[o:o + len(g)] = g
        fix_crc(out, 0)
        return bytes(out)

    def gci(self, us_gci, jp_template):
        assert us_gci[:4] == b'G2ME' and jp_template[:4] == b'G2MJ'
        jp_hash = struct.unpack('>I', jp_template[SLOTS[0] + 8:SLOTS[0] + 12])[0]
        out = bytearray(jp_template[:SLOTS[0]])      # JP GCI header + banner/icon/comment block
        for s in SLOTS: out += self.slot(us_gci[s:s + BLOCK], jp_hash)
        return bytes(out)

# ------------------------------------------------------------------ logbook
def fill_logbook(v, gci):
    b = bytearray(gci); n = 0
    for s in SLOTS:
        S = bytes(b[s:s + BLOCK])
        for _i, off, G in games(v, S):
            p = parse_game(v, G)['players'][0]
            for k in range(4, len(v.scans)):          # "scanned" bit of every logbook scan
                bit = (s + off) * 8 + p['scan_pos'] + 2 * k
                b[bit >> 3] |= 0x80 >> (bit & 7)
            n += 1
        fix_crc(b, s)
    return bytes(b), n

# ------------------------------------------------------------------ CLI
def info(v, gci):
    print('game id', gci[:6].decode())
    for k, s in enumerate(SLOTS):
        S = gci[s:s + BLOCK]
        cnt, h, x = struct.unpack('>III', S[4:16])
        print('\nslot %d: crc %s, counter %d, data hash %08x, files in use %s' %
              (k, 'ok' if slot_crc_ok(S) else 'BAD', cnt, h, list(S[16:19])))
        sy = parse_syst(v, S)
        print('  system: last file %d, skippable cutscenes %d/%d' % (sy['last_file'] + 1, sum(sy['cine']), len(sy['cine'])))
        print('  ' + ', '.join('%s=%d' % kv for kv in sy['vars'].items()))
        for i, _off, G in games(v, S):
            g = parse_game(v, G); p = g['players'][0]; it = items(p)
            t = struct.unpack('>d', struct.pack('>II', g['head'][5], g['head'][6]))[0]
            sc = sum(x for x, _ in list(p['scans'].values())[4:])
            print('  file %d: play time %d:%02d:%02d, item %% %d, energy tanks %d, missiles %d, power bombs %d, scans %d/%d, areas visited %d' %
                  (i + 1, t // 3600, t % 3600 // 60, t % 60, it[47][0], it[42][1], it[44][1], it[43][1],
                   sc, len(v.scans) - 4, sum(sum(w['visited']) for w in g['worlds'].values())))

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest='cmd', required=True)
    a = sub.add_parser('info'); a.add_argument('save'); a.add_argument('--data', required=True)
    a = sub.add_parser('us2jp'); a.add_argument('us_save'); a.add_argument('jp_template'); a.add_argument('out')
    a.add_argument('--us', required=True); a.add_argument('--jp', required=True)
    a = sub.add_parser('logbook'); a.add_argument('save'); a.add_argument('out'); a.add_argument('--data', required=True)
    args = ap.parse_args()
    if args.cmd == 'info':
        info(Version(args.data), open(args.save, 'rb').read())
    elif args.cmd == 'us2jp':
        c = Converter(Version(args.us), Version(args.jp))
        out = c.gci(open(args.us_save, 'rb').read(), open(args.jp_template, 'rb').read())
        open(args.out, 'wb').write(out); print('\n'.join(c.log)); print('wrote', args.out)
    elif args.cmd == 'logbook':
        out, n = fill_logbook(Version(args.data), open(args.save, 'rb').read())
        open(args.out, 'wb').write(out); print('filled logbook in %d game file copies -> %s' % (n, args.out))

if __name__ == '__main__':
    main()
