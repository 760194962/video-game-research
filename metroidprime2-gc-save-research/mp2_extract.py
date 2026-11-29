#!/usr/bin/env python3
"""Extract the save-related game data of Metroid Prime 2: Echoes (GameCube)
from your own disc image (ISO/GCM, or Dolphin RVZ) into a small JSON file.

    python3 mp2_extract.py "Metroid Prime 2 - Echoes (USA).rvz" G2ME.json

The JSON holds, per world: the SAVW lists (cinematics, memory relays, doors,
unmappable objects, scans, env vars) and the MLVL script-layer names/defaults,
plus the HINT names.  mp2_save.py needs one JSON per game version.

RVZ support needs `pip install zstandard` (only zstd-compressed RVZ is handled).
"""
import json, os, struct, sys

# ------------------------------------------------------------------ disc access
class ISO:
    def __init__(self, path): self.f = open(path, 'rb')
    def read(self, off, n): self.f.seek(off); return self.f.read(n)

class RVZ:
    """Minimal RVZ reader for GameCube discs (zstd compression only)."""
    def __init__(self, path):
        import zstandard
        self.f = open(path, 'rb'); self.z = zstandard.ZstdDecompressor()
        assert self._rd(0, 4) == b'RVZ\x01', 'not an RVZ file'
        disc = self._rd(0x48, 0xdc)
        dtype, comp, _lvl, self.chunk = struct.unpack('>IIiI', disc[:16])
        assert dtype == 1, 'only GameCube RVZ is supported'
        assert comp == 5, 'only zstd-compressed RVZ is supported'
        self.dhead = disc[16:16 + 0x80]
        p = 16 + 0x80 + 16 + 20
        nraw, rawoff, rawsz, ngrp, grpoff, grpsz = struct.unpack('>IQIIQI', disc[p:p + 32])
        raws = self._zd(self._rd(rawoff, rawsz)); groups = self._zd(self._rd(grpoff, grpsz))
        self.raw = [struct.unpack('>QQII', raws[i * 24:i * 24 + 24]) for i in range(nraw)]
        self.grp = [struct.unpack('>III', groups[i * 12:i * 12 + 12]) for i in range(ngrp)]
    def _rd(self, o, n): self.f.seek(o); return self.f.read(n)
    def _zd(self, b): return self.z.decompressobj().decompress(b)
    def _group(self, gi, size):
        off, sz, packed = self.grp[gi]
        compressed = sz >> 31; sz &= 0x7fffffff
        if sz == 0: return b'\0' * size
        data = self._rd(off * 4, sz)
        if compressed: data = self._zd(data)
        if packed:          # junk (padding) runs are replaced by zeros; file data is exact
            out = bytearray(); i = 0
            while i < len(data) and len(out) < size:
                n = struct.unpack('>I', data[i:i + 4])[0]; i += 4
                if n >> 31: n &= 0x7fffffff; i += 68; out += b'\0' * n
                else: out += data[i:i + n]; i += n
            data = bytes(out)
        return data
    def read(self, o, n):
        out = bytearray()
        if o < 0x80:
            k = min(n, 0x80 - o); out += self.dhead[o:o + k]; o += k; n -= k
        while n > 0:
            for ro, rs, gi, _ng in self.raw:
                if ro <= o < ro + rs: break
            else: raise ValueError('offset %#x not in disc' % o)
            base = ro - ro % 0x8000
            g = (o - base) // self.chunk; gstart = base + g * self.chunk
            d = self._group(gi + g, min(self.chunk, ro + rs - gstart))
            k = min(n, gstart + len(d) - o)
            out += d[o - gstart:o - gstart + k]; o += k; n -= k
        return bytes(out)

def open_disc(path):
    with open(path, 'rb') as f: magic = f.read(4)
    return RVZ(path) if magic == b'RVZ\x01' else ISO(path)

# ------------------------------------------------------------------ FST / PAK / LZO
def fst(disc):
    h = disc.read(0, 0x440); fo, fsz = struct.unpack('>II', h[0x424:0x42c])
    F = disc.read(fo, fsz); n = struct.unpack('>I', F[8:12])[0]; st = n * 12
    files = {}; dirs = []
    for i in range(1, n):
        while dirs and i >= dirs[-1][0]: dirs.pop()
        a, b, c = struct.unpack('>III', F[i * 12:i * 12 + 12])
        e = F.index(b'\0', st + (a & 0xffffff)); name = F[st + (a & 0xffffff):e].decode('latin1')
        p = (dirs[-1][1] if dirs else '') + '/' + name
        if a >> 24: dirs.append((c, p))
        else: files[p] = (b, c)
    return files

def lzo1x(src):
    out = bytearray(); i = 0; state = 0
    def match(dist, L):
        p = len(out) - dist
        if dist >= L: out.extend(out[p:p + L])
        else:
            for k in range(L): out.append(out[p + k])
    if src[0] > 17:
        t = src[0] - 17; i = 1; out += src[i:i + t]; i += t; state = 4 if t >= 4 else t
    while True:
        t = src[i]; i += 1
        if t < 16:
            if state == 0:
                if t == 0:
                    while src[i] == 0: t += 255; i += 1
                    t += 15 + src[i]; i += 1
                t += 3; out += src[i:i + t]; i += t; state = 4; continue
            elif state < 4: dist = 1 + (t >> 2) + (src[i] << 2); i += 1; L = 2
            else: dist = 0x801 + (t >> 2) + (src[i] << 2); i += 1; L = 3
            s = t & 3
        elif t >= 64:
            L = (t >> 5) + 1; dist = 1 + ((t >> 2) & 7) + (src[i] << 3); i += 1; s = t & 3
        elif t >= 32:
            L = t & 31
            if L == 0:
                while src[i] == 0: L += 255; i += 1
                L += 31 + src[i]; i += 1
            L += 2; d = src[i] | (src[i + 1] << 8); i += 2; dist = 1 + (d >> 2); s = d & 3
        else:
            L = t & 7
            if L == 0:
                while src[i] == 0: L += 255; i += 1
                L += 7 + src[i]; i += 1
            L += 2; d = src[i] | (src[i + 1] << 8); i += 2
            dist = ((t & 8) << 11) + (d >> 2)
            if dist == 0: break
            dist += 0x4000; s = d & 3
        match(dist, L); out += src[i:i + s]; i += s; state = s
    return bytes(out)

def pak_resources(disc, off):
    h = disc.read(off, 0x80000)
    assert struct.unpack('>HH', h[:4]) == (3, 5), 'unexpected PAK version'
    p = 8; nn = struct.unpack('>I', h[p:p + 4])[0]; p += 4
    for _ in range(nn):
        p += 8; l = struct.unpack('>I', h[p:p + 4])[0]; p += 4 + l
    rn = struct.unpack('>I', h[p:p + 4])[0]; p += 4
    for _ in range(rn):
        c, t, rid, sz, o = struct.unpack('>I4sIII', h[p:p + 20]); p += 20
        yield c, t.decode(), rid, sz, off + o

def resource(disc, r):
    c, _t, _id, sz, o = r; raw = disc.read(o, sz)
    if not c: return raw
    dsz = struct.unpack('>I', raw[:4])[0]; p = 4; out = b''
    while len(out) < dsz:
        n = struct.unpack('>h', raw[p:p + 2])[0]; p += 2
        if n < 0: out += raw[p:p - n]; p -= n
        else: out += lzo1x(raw[p:p + n]); p += n
    return out[:dsz]

# ------------------------------------------------------------------ formats
def parse_savw(d):
    p = 0
    def u():
        nonlocal p; v = struct.unpack('>I', d[p:p + 4])[0]; p += 4; return v
    def arr(f): return [f() for _ in range(u())]
    def env():
        nonlocal p
        e = d.index(b'\0', p); s = d[p:e].decode(); p = e + 1; return (s, u(), u(), u())
    assert u() == 0xC001D00D and u() == 5, 'not an MP2 SAVW'
    o = {'areas': u()}
    o['cine'] = arr(u); o['relay'] = arr(u); o['layer'] = arr(lambda: (u(), u()))
    o['door'] = arr(u); o['scan'] = arr(lambda: (u(), u()))
    o['sysenv'] = arr(env); o['gameenv'] = arr(env); o['unmap'] = arr(u)
    return o

def mlvl_layers(d, nareas):
    """Find the layer-flag / layer-name block near the end of an MP2 MLVL."""
    for p in range(len(d) - 4, 0, -1):
        if struct.unpack('>I', d[p:p + 4])[0] != nareas: continue
        q = p + 4; cnts = []
        for _ in range(nareas):
            if q + 12 > len(d): break
            n, fl = struct.unpack('>IQ', d[q:q + 12]); q += 12
            if not 0 < n <= 64: break
            cnts.append((n, fl))
        if len(cnts) != nareas: continue
        if struct.unpack('>I', d[q:q + 4])[0] != sum(c for c, _ in cnts): continue
        q += 4; names = []
        for _ in range(sum(c for c, _ in cnts)):
            e = d.index(b'\0', q); names.append(d[q:e].decode('latin1')); q = e + 1
        res = []; k = 0
        for n, fl in cnts:
            res.append([(names[k + j], (fl >> j) & 1) for j in range(n)]); k += n
        return res
    raise ValueError('MLVL layer table not found')

def parse_hint(d):
    n = struct.unpack('>I', d[8:12])[0]; p = 12; names = []
    for _ in range(n):
        e = d.index(b'\0', p); names.append(d[p:e].decode()); p = e + 1
        lc = struct.unpack('>I', d[p + 16:p + 20])[0]; p += 20 + 16 * lc
    return names

# ------------------------------------------------------------------ main
def extract(path):
    disc = open_disc(path)
    gid = disc.read(0, 6).decode()
    assert gid[:3] == 'G2M', 'not Metroid Prime 2: Echoes (%s)' % gid
    savw = {}; mlvl = {}; hints = None
    for name, (off, _sz) in sorted(fst(disc).items()):
        if not name.lower().endswith('.pak'): continue
        for r in pak_resources(disc, off):
            if r[1] == 'SAVW': savw[r[2]] = parse_savw(resource(disc, r))
            elif r[1] == 'MLVL': mlvl[r[2]] = resource(disc, r)
            elif r[1] == 'HINT': hints = parse_hint(resource(disc, r))
    worlds = {}
    for wid, d in mlvl.items():
        sid = [k for k in savw if struct.pack('>I', k) in d[:0x40]]
        assert len(sid) == 1, 'cannot match SAVW for MLVL %08x' % wid
        S = savw[sid[0]]
        worlds['%08x' % wid] = {
            'savw': '%08x' % sid[0], 'areas': S['areas'], 'cine': S['cine'], 'relay': S['relay'],
            'door': S['door'], 'unmap': S['unmap'], 'scan': S['scan'],
            'sysenv': [e[0] for e in S['sysenv']], 'gameenv': [e[0] for e in S['gameenv']],
            'layers': mlvl_layers(d, S['areas'])}
    return {'game_id': gid, 'worlds': worlds, 'hints': hints}

if __name__ == '__main__':
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    data = extract(sys.argv[1])
    with open(sys.argv[2], 'w') as f: json.dump(data, f, separators=(',', ':'))
    print('%s: %d worlds, %d hints -> %s' % (data['game_id'], len(data['worlds']), len(data['hints']), sys.argv[2]))
