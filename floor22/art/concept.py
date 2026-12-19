"""FLOOR 22 | Art concept. Civilian mid-century pixel art.

The grid: one cell is a 64x32 diamond. Floor tiles cover 2x2 cells, every
piece of furniture fits inside one 1x1 cell, and a wall panel is one cell wide
and three cells high (96 px). People are about 44 px tall.

Light comes from the top left: tops are lightest, left faces mid, right faces
dark. Every object gets a 1 px outline and a soft contact shadow. Lamps and
windows glow: a soft falloff on the room plus a bloom around the source,
banded and ordered-dithered so it stays pixel art.

Run: python3 art/concept.py
"""
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from pathlib import Path
import math
import numpy as np

OUT = Path(__file__).parent
TW, TH, UNIT = 32, 16, 32
WALL = 3 * UNIT

PAL = {
 'ink':'2b2420','tobacco':'4a3426','walnut':'6b4430','walnut_l':'8a5a3c',
 'teak':'a86f45','teak_l':'c48a58','oak':'d3a66e','oak_l':'e2bf88',
 'linen':'f7f0dc','cream':'f1e6cc','plaster':'e6d6b4','plaster_d':'cdb994',
 'mustard':'d4a23c','mustard_d':'a87c26','olive':'7d7a3a','olive_d':'5a5a2c',
 'terracotta':'b8573a','terracotta_d':'8c3f2a','rose':'c97a6a',
 'teal':'3f8a84','teal_l':'6fb3a8','turquoise':'9fd3c4',
 'sky':'cfe3e0','sky_d':'9fc2c8','steel':'8c949a','steel_l':'bfc1bb','slate':'5a6470',
 'leaf':'6a9a4a','leaf_d':'3e6234','brass':'c9962d','navy':'2f3a4f','charcoal':'3f3d40',
}
C = {k: tuple(bytes.fromhex(v)) for k, v in PAL.items()}
def col(c):
    if isinstance(c, str): return C[c] if c in C else tuple(bytes.fromhex(c))
    return tuple(c[:3])
def sh(c, f):
    c = col(c); return tuple(max(0, min(255, int(v * f))) for v in c)
def c4(c): return col(c) + (255,)
def h(*a):
    n = 0
    for v in a: n = (n * 73856093) ^ (int(v * 1000003) & 0xffffffff)
    n = ((n ^ (n >> 13)) * 1274126177) & 0xffffffff
    return (n ^ (n >> 16)) / 2**32
fr = lambda v: v - math.floor(v)
BAYER = ((0, 8, 2, 10), (12, 4, 14, 6), (3, 11, 1, 9), (15, 7, 13, 5))
def dith(v, x, y, levels): return math.floor(v * levels + BAYER[y % 4][x % 4] / 16) / levels
NIGHT = False
LIT = (246, 206, 128)
FACE = {'top': 1.0, 'left': .86, 'right': .70}

# --- canvas -----------------------------------------------------------------
class Canvas:
    def __init__(s, w, hgt, ox, oy, main=None):
        s.w, s.h, s.ox, s.oy = w, hgt, ox, oy
        s.im = Image.new('RGBA', (w, hgt), (0, 0, 0, 0)); s.px = s.im.load(); s.d = ImageDraw.Draw(s.im)
        s.main = main or s
        if main is None:
            s.emit = Image.new('L', (w, hgt), 0); s.sun = Image.new('L', (w, hgt), 0); s.cover = Image.new('L', (w, hgt), 0)
        s.ed = ImageDraw.Draw(s.main.emit)
    def S(s, x, y, z=0): return (s.ox + (x - y) * TW, s.oy + (x + y) * TH - z)
    def put(s, x, y, c, f=1.0):
        if c is None or not (0 <= x < s.w and 0 <= y < s.h): return
        s.px[x, y] = (sh(c, f) if f != 1 else col(c)) + (255,)
    def rect(s, x, y, w, hh, c): s.d.rectangle((x, y, x + w - 1, y + hh - 1), c4(c))
    def ell(s, cx, cy, rx, ry, c): s.d.ellipse((cx - rx, cy - ry, cx + rx - 1, cy + ry - 1), c4(c))
    def line(s, a, b, c, w=1): s.d.line((a, b), c4(c), w)
    def poly(s, pts, c): s.d.polygon(pts, c4(c))
    def floor(s, x0, y0, x1, y1, tex, z=0, f=1.0, ao=False, sun=None):
        xs = [s.S(x, y, z) for x in (x0, x1) for y in (y0, y1)]
        sp = s.main.sun.load() if sun else None
        for sy in range(int(min(p[1] for p in xs)), int(max(p[1] for p in xs)) + 1):
            for sx in range(int(min(p[0] for p in xs)), int(max(p[0] for p in xs)) + 1):
                a = (sx + .5 - s.ox) / TW; b = (sy + .5 - s.oy + z) / TH
                x, y = (a + b) / 2, (b - a) / 2
                if not (x0 <= x < x1 and y0 <= y < y1): continue
                k = f
                if ao:
                    e = min(x - x0, y - y0)
                    if e < .3: k *= .78 + .22 * dith(e / .3, sx, sy, 4)
                s.put(sx, sy, tex(x, y), k)
                if sp and 0 <= sx < s.w and 0 <= sy < s.h and sun(x, y): sp[sx, sy] = 255
    def faceY(s, x0, x1, Y, z0, z1, tex, f=FACE['left']):
        a, b = s.S(x0, Y), s.S(x1, Y)
        for sx in range(int(round(a[0])), int(round(b[0]))):
            x = (sx + .5 - s.ox) / TW + Y; base = s.oy + (x + Y) * TH
            for z in range(z0, z1): s.put(sx, int(base - z - .5), tex(x - x0, z - z0), f)
    def faceX(s, y0, y1, X, z0, z1, tex, f=FACE['right']):
        a, b = s.S(X, y1), s.S(X, y0)
        for sx in range(int(round(a[0])), int(round(b[0]))):
            y = X - (sx + .5 - s.ox) / TW; base = s.oy + (X + y) * TH
            for z in range(z0, z1): s.put(sx, int(base - z - .5), tex(y - y0, z - z0), f)
    def box(s, x, y, w, d, z, hh, top, left=None, right=None):
        t = lambda c: c if callable(c) else (lambda *_: c)
        left = top if left is None else left; right = left if right is None else right
        s.faceY(x, x + w, y + d, z, z + hh, t(left)); s.faceX(y, y + d, x + w, z, z + hh, t(right))
        s.floor(x, y, x + w, y + d, t(top), z + hh)
    # main canvas only
    def shadow(s, x, y, w, d, k=.62, m=.28):
        px = s.im.load()
        xs = [s.S(a, b) for a in (x - m, x + w + m) for b in (y - m, y + d + m)]
        for sy in range(int(min(p[1] for p in xs)), int(max(p[1] for p in xs)) + 1):
            for sx in range(int(min(p[0] for p in xs)), int(max(p[0] for p in xs)) + 1):
                if not (0 <= sx < s.w and 0 <= sy < s.h): continue
                a = (sx + .5 - s.ox) / TW; b = (sy + .5 - s.oy) / TH
                wx, wy = (a + b) / 2, (b - a) / 2
                dx = max(x - wx, 0, wx - x - w); dy = max(y - wy, 0, wy - y - d)
                dd = math.hypot(dx, dy)
                if dd >= m: continue
                f = k + (1 - k) * dith((dd / m) ** .8, sx, sy, 5)
                r, g, bb, al = px[sx, sy]
                if al: px[sx, sy] = (int(r * f), int(g * f), int(bb * f), al)
    def obj(s, fn, *a, shadow=None):
        if shadow: s.shadow(*shadow)
        L = Canvas(s.w, s.h, s.ox, s.oy, s)
        r = fn(L, *a)
        outline(L.im)
        s.im.alpha_composite(L.im); s.cover.paste(255, mask=L.im.split()[3])
        return r

def outline(im):
    a = np.array(im); A = a[..., 3] > 0; out = a.copy()
    for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        src = np.roll(np.roll(a, dy, 0), dx, 1); sA = src[..., 3] > 0
        m = (~A) & sA & (out[..., 3] == 0)
        out[m, :3] = (src[m, :3] * .42 + np.array(C['ink']) * .2).astype(np.uint8); out[m, 3] = 255
    im.paste(Image.fromarray(out))

# --- floors: every tile is 2x2 cells ----------------------------------------------
def parquet(x, y):  # basketweave: each 2x2 square is six oak strips, turning a quarter each square
    tx, ty = math.floor(x / 2), math.floor(y / 2); u, v = fr(x / 2), fr(y / 2)
    if u < .01 or v < .02: return 'teak'
    turn = (tx + ty) % 2; a, b = (u, v) if turn else (v, u)
    if fr(a * 6) < .07: return 'teak'
    st = math.floor(a * 6); r = h(tx, ty, st)
    c = 'oak' if r < .5 else 'oak_l' if r < .85 else 'teak_l'
    if h(st, math.floor(b * 30), tx) < .09: return sh(c, .92)
    return c
def rug(x0, y0, x1, y1):
    def t(x, y):
        e = min(x - x0, x1 - x, y - y0, y1 - y)
        if e < .05: return 'mustard_d'
        if e < .16: return 'mustard'
        if e < .2: return 'cream'
        if e < .25: return 'terracotta_d'
        u, v = fr((x - x0) / 2) * 2 - 1, fr((y - y0) / 2) * 2 - 1  # one starburst per 2x2
        r = abs(u) + abs(v)
        if r < .18: return 'mustard'
        if .45 < r < .52 or (abs(u) < .04 and r < .7) or (abs(v) < .07 and r < .7): return 'rose'
        if max(abs(u), abs(v)) > .93: return 'terracotta_d'
        return 'terracotta'
    return t
def lino(base, fl):
    def t(x, y):
        if fr(x / 2) < .01 or fr(y / 2) < .02: return sh(base, .88)
        r = h(math.floor(x * 64), math.floor(y * 64))
        return fl[int(r * 997) % len(fl)] if r < .022 else base
    return t
def terrazzo(x, y):
    if fr(x / 2) < .01 or fr(y / 2) < .02: return 'brass'
    r = h(math.floor(x * 24), math.floor(y * 24))
    if r < .16: return ['plaster_d', 'terracotta', 'teal_l', 'olive', 'cream'][int(r * 1e4) % 5]
    return 'plaster'
def checks(x, y):
    u, v = fr(x / 2), fr(y / 2)
    if u < .01 or v < .02: return 'plaster_d'
    return 'cream' if (u < .5) == (v < .5) else 'terracotta'

# --- walls: panels one cell wide and three cells high ----------------------------
def wainscot(t, z):
    if z < 5: return 'walnut'
    if z < 30:
        if fr(t * 4) < .05: return 'walnut_l'
        return 'teak' if h(math.floor(t * 64), z // 3) > .12 else 'teak_l'
    if z < 32: return 'walnut_l'
    if z < 34: return 'teak_l'
    return None
def plaster(t, z):
    w = wainscot(t, z)
    if w: return w
    if z >= WALL - 5: return 'cream' if z >= WALL - 2 else 'plaster_d'
    if fr(t) < .02: return 'plaster_d'
    return 'plaster' if h(math.floor(t * 64), z) > .05 else sh('plaster', .97)
def window(t, z, open_=.5):
    w = wainscot(t, z)
    if w: return w
    if z >= WALL - 5: return 'cream' if z >= WALL - 2 else 'plaster_d'
    u = fr(t)
    if z < 38 or z >= WALL - 8 or u < .07 or u > .93: return 'walnut' if (z < 40 or u < .09 or u > .91 or z >= WALL - 10) else 'plaster'
    if 74 <= z < 77: return 'walnut'
    if z >= 77:  # transom: open sky
        return 'navy' if NIGHT else 'sky'
    top = 40 + (74 - 40) * open_
    if z > top: return 'linen' if z % 3 else 'plaster_d'  # venetian blind
    if z > top - 2: return 'walnut_l'
    bh = 58 + 6 * (math.floor(t) % 2)  # the Roosevelt Hotel across the street, in brick
    if z < bh:
        if bh - 2 <= z: return 'charcoal' if NIGHT else 'plaster'
        if z % 6 in (2, 3, 4) and .25 < fr(u * 3) < .6:
            if NIGHT: return LIT if h(math.floor(t * 3 + u * 3), z // 6) < .45 else 'ink'
            return 'navy'
        if z % 6 == 1 and .2 < fr(u * 3) < .65: return 'charcoal' if NIGHT else 'cream'
        return 'charcoal' if NIGHT else 'teak'
    return 'navy' if NIGHT else ('sky' if z > 60 else 'sky_d')

def wall_left(H):
    def f(t, z):
        if 4.12 < t < 4.88 and z < 74:  # office door with a frosted pane
            if t < 4.17 or t > 4.83 or z > 70: return 'walnut'
            if 4.3 < t < 4.7 and 42 < z < 64:
                if z == 52 and 4.38 < t < 4.62 and fr(t * 40) < .6: return 'ink'  # N. HALE
                return 'sky'
            if 4.21 < t < 4.26 and 33 < z < 37: return 'brass'
            return 'teak' if fr(t * 6) > .08 else 'teak_l'
        if abs(t - 3.5) * 64 < 9 and abs(z - 76) < 9:  # clock
            dx, dz = (t - 3.5) * 64 * .55, z - 76
            r = math.hypot(dx, dz)
            if r < 6.5:
                if (abs(dz) < .8 and 0 < dx < 4) or (abs(dx) < .8 and 0 < dz < 5): return 'ink'
                return 'linen'
            if r < 8: return 'brass'
        if 5.18 < t < 5.82 and 46 < z < 80:  # a framed elevation
            if t < 5.22 or t > 5.78 or z < 49 or z > 77: return 'walnut'
            if z == 54 and 5.28 < t < 5.72: return 'teal'
            if 54 < z < 72 and 5.32 < t < 5.68:
                if fr(t * 20) < .25 or z % 4 == 0: return 'teal_l'
            if 54 < z < 60 and abs(t - 5.5) * 64 < (z - 54) * 1.6: return 'teal_l'
            return 'linen'
        return plaster(t, z)
    return f

# --- people ----------------------------------------------------------------------
LOOK = {
 'nick':    dict(suit='navy', skin='f0c4a0', hair='tobacco', style='short', tie='mustard'),
 'pruitt':  dict(suit='charcoal', skin='e6b99c', hair='d8d4cc', style='bald', tie='navy', glasses=1, square=1),
 'hensley': dict(suit='6b5a3f', skin='e0aa84', hair='2a1c12', style='slick', tie='mustard'),
 'dee':     dict(suit='rose', skirt='charcoal', skin='d9a07a', hair='1e1410', style='bouffant', blouse=1),
 'margaret':dict(suit='8fb0c8', skirt='slate', skin='ecc3a6', hair='9a9284', style='bun', glasses=1, pearls=1, blouse=1),
 'frank':   dict(suit='linen', trousers='7a6a52', skin='e2ae8a', hair='3a2a1e', style='messy', tie='terracotta', sleeves=1),
 'ruth':    dict(suit='8fa07a', skirt='7a5a3a', skin='e8b894', hair='8a4428', style='bob', cardigan=1, blouse=1),
 'arthur':  dict(suit='7a6a5a', skin='e6c0a0', hair='7a5a3a', style='short', turtle='charcoal', glasses=1, tache=1),
 'teddy':   dict(suit='9a9a94', skin='f0c4a0', hair='d8b060', style='crew', tie='navy'),
 'lou':     dict(suit='7a2e2e', skin='b07a52', hair='2a2a2a', style='cap', buttons=1),
 'hattie':  dict(suit='c98a9a', skirt='c98a9a', skin='f0ccb0', hair='d6d0c6', style='curly', floral=1, cardigan=1),
}
def person(s, cx, fy, L):
    cx, fy = int(cx), int(fy); R = s.rect; P = s.put
    skin, hair, suit = col(L['skin']), col(L['hair']), col(L['suit'])
    g = lambda k, d: col(L[k]) if k in L else d
    dark = sh(suit, .74)
    if 'skirt' in L:
        sk = g('skirt', suit)
        R(cx - 3, fy - 8, 2, 7, sh(skin, .92)); R(cx + 1, fy - 8, 2, 7, sh(skin, .82))
        R(cx - 4, fy - 1, 3, 1, 'ink'); R(cx + 1, fy - 1, 3, 1, 'ink')
        R(cx - 5, fy - 17, 11, 9, sk); R(cx + 2, fy - 17, 4, 9, sh(sk, .78)); R(cx - 5, fy - 9, 11, 1, sh(sk, .7))
        if L.get('floral'):
            for i in range(16): P(cx - 5 + int(h(i, 1) * 10), fy - 17 + int(h(i, 2) * 9), 'linen' if i % 2 else 'leaf')
    else:
        tr = g('trousers', suit)
        R(cx - 4, fy - 16, 3, 14, tr); R(cx + 1, fy - 16, 3, 14, sh(tr, .76)); P(cx - 3, fy - 10, sh(tr, 1.12))
        R(cx - 5, fy - 2, 4, 2, 'ink'); R(cx + 1, fy - 2, 4, 2, 'ink'); P(cx - 4, fy - 2, 'charcoal')
    R(cx - 6, fy - 31, 12, 15, suit); R(cx + 2, fy - 31, 4, 15, dark); R(cx - 6, fy - 31, 1, 15, sh(suit, 1.12))
    if L.get('turtle'):
        t = col(L['turtle']); R(cx - 2, fy - 31, 4, 14, t); R(cx - 2, fy - 33, 4, 2, t)
    elif L.get('sleeves'):
        R(cx - 6, fy - 31, 12, 15, 'linen'); R(cx + 2, fy - 31, 4, 15, 'plaster_d')
        R(cx - 1, fy - 30, 2, 10, g('tie', C['ink'])); R(cx - 6, fy - 17, 12, 1, 'walnut'); P(cx, fy - 17, 'brass')
    elif L.get('blouse'):
        R(cx - 2, fy - 31, 4, 3, 'linen'); P(cx - 1, fy - 28, 'linen')
        if L.get('cardigan') and not L.get('floral'):
            R(cx - 1, fy - 28, 2, 12, 'linen')
            for i in range(4): P(cx + 1, fy - 27 + 3 * i, 'brass')
    else:
        R(cx - 2, fy - 31, 4, 9, 'linen'); R(cx - 3, fy - 30, 1, 6, sh(suit, 1.15)); R(cx + 2, fy - 30, 1, 6, dark)
        if L.get('tie'): R(cx - 1, fy - 30, 2, 9, g('tie', C['ink'])); P(cx - 1, fy - 30, sh(g('tie', C['ink']), .7))
        if L.get('buttons'):
            for i in range(6): P(cx - 4 + 7 * (i % 2), fy - 28 + 4 * (i // 2), 'brass')
    if L.get('floral'): R(cx - 6, fy - 31, 3, 14, 'plaster'); R(cx + 3, fy - 31, 3, 14, 'plaster_d')
    if L.get('square'): R(cx - 5, fy - 28, 2, 1, 'linen')
    if L.get('pearls'):
        for i in range(4): P(cx - 2 + i, fy - 31 + (1 if 0 < i < 3 else 0), 'linen')
    arm = col('linen') if L.get('sleeves') else suit
    R(cx - 8, fy - 30, 2, 11, sh(arm, 1.05)); R(cx + 6, fy - 30, 2, 11, sh(arm, .72))
    if L.get('sleeves'): R(cx - 8, fy - 23, 2, 4, skin); R(cx + 6, fy - 23, 2, 4, sh(skin, .85))
    R(cx - 8, fy - 19, 2, 2, skin); R(cx + 6, fy - 19, 2, 2, sh(skin, .85))
    R(cx - 1, fy - 33, 3, 2, sh(skin, .82))
    R(cx - 4, fy - 42, 8, 9, skin); R(cx + 2, fy - 41, 2, 8, sh(skin, .88)); P(cx - 5, fy - 38, skin); P(cx + 4, fy - 38, sh(skin, .85))
    P(cx - 2, fy - 38, 'ink'); P(cx + 1, fy - 38, 'ink'); R(cx - 1, fy - 35, 2, 1, sh(skin, .72)); P(cx - 3, fy - 36, sh(skin, 1.0))
    if L.get('glasses'):
        for gx in (cx - 3, cx):
            for dx, dy in ((0, 0), (1, 0), (2, 0), (0, 2), (2, 2), (0, 1), (2, 1)): P(gx + dx, fy - 39 + dy, 'ink')
            P(gx + 1, fy - 38, skin)
        P(cx - 2, fy - 38, 'ink'); P(cx + 1, fy - 38, 'ink')
    if L.get('tache'): R(cx - 2, fy - 36, 4, 1, hair)
    st = L['style']; hd = sh(hair, .8)
    if st == 'bald': R(cx - 4, fy - 40, 1, 4, hair); R(cx + 3, fy - 40, 1, 4, hair); R(cx - 2, fy - 42, 3, 1, sh(skin, 1.06))
    elif st == 'cap':
        R(cx - 5, fy - 46, 10, 5, suit); R(cx + 2, fy - 46, 3, 5, dark); R(cx - 5, fy - 42, 10, 1, 'brass'); R(cx - 6, fy - 41, 8, 1, 'ink'); R(cx - 4, fy - 40, 1, 2, hair)
    elif st == 'bun': R(cx - 4, fy - 43, 8, 3, hair); R(cx - 4, fy - 40, 1, 3, hair); R(cx - 2, fy - 46, 4, 3, hair); R(cx + 1, fy - 46, 1, 3, hd)
    elif st == 'bob': R(cx - 5, fy - 43, 10, 3, hair); R(cx - 5, fy - 40, 2, 6, hair); R(cx + 3, fy - 40, 2, 6, hd); R(cx - 3, fy - 41, 4, 1, hair)
    elif st == 'bouffant': R(cx - 5, fy - 46, 10, 6, hair); R(cx - 6, fy - 43, 2, 7, hair); R(cx + 4, fy - 43, 2, 7, hd); R(cx - 3, fy - 47, 6, 1, hair); P(cx - 3, fy - 45, sh(hair, 1.8))
    elif st == 'curly':
        for i in range(12): R(cx - 5 + (i % 6) * 2, fy - 45 + (i // 6) * 2 + (i % 2), 2, 2, hair if i % 3 else hd)
        R(cx - 5, fy - 41, 1, 3, hair); R(cx + 4, fy - 41, 1, 3, hd)
    elif st == 'crew': R(cx - 4, fy - 43, 8, 2, hair); R(cx - 4, fy - 41, 1, 2, hair)
    elif st == 'slick': R(cx - 4, fy - 44, 8, 3, hair); R(cx - 4, fy - 41, 1, 3, hair); R(cx - 1, fy - 44, 3, 1, sh(hair, 2.2))
    elif st == 'messy': R(cx - 4, fy - 44, 8, 3, hair); R(cx - 4, fy - 41, 1, 3, hair); P(cx + 2, fy - 45, hair); P(cx - 2, fy - 45, hair); R(cx - 3, fy - 41, 3, 1, hair)
    else: R(cx - 4, fy - 44, 8, 3, hair); R(cx - 4, fy - 41, 1, 3, hair); R(cx + 1, fy - 41, 3, 1, hair); R(cx + 2, fy - 44, 2, 3, hd)

# --- furniture: each piece fits one 1x1 cell -------------------------------------------
def grain(base, dark, n=40):
    return lambda a, b: dark if h(math.floor(a * n), math.floor(b / 3)) < .1 else base
def desk(c, i, j):
    for ly in (j + .2, j + .74):
        c.box(i + .1, ly, .06, .06, 0, 22, 'brass')
    def drawers(a, z):
        if z in (8, 15) or z < 2: return 'tobacco'
        if z in (4, 11, 18) and .35 < a / .32 < .65: return 'brass'
        return 'walnut'
    c.box(i + .6, j + .16, .32, .68, 0, 22, 'walnut', drawers, grain('walnut', 'tobacco'))
    c.box(i + .14, j + .18, .46, .05, 8, 14, 'walnut')
    c.box(i + .04, j + .1, .92, .8, 22, 3, grain('walnut_l', 'walnut', 60), 'teak', 'walnut')
    c.floor(i + .3, j + .32, i + .66, j + .72, lambda x, y: 'olive_d' if (x - i < .32 or y - j < .34) else 'olive', 25)  # blotter
    c.floor(i + .38, j + .42, i + .58, j + .62, lambda x, y: 'teal_l' if fr((y - j) * 25) < .15 else 'linen', 25)
    lamp(c, i + .18, j + .3, 25, small=True)
    x, y = c.S(i + .8, j + .3, 25)  # telephone
    c.rect(x - 5, y - 4, 10, 4, 'ink'); c.rect(x - 6, y - 7, 12, 3, 'charcoal'); c.rect(x - 6, y - 7, 2, 2, 'ink'); c.rect(x + 4, y - 7, 2, 2, 'ink'); c.put(int(x), int(y - 2), 'linen')
    x, y = c.S(i + .78, j + .7, 25)  # ashtray
    c.ell(x, y, 4, 2, 'steel_l'); c.put(int(x), int(y), 'charcoal')
def swivel(c, i, j):
    x, y = c.S(i + .5, j + .5)
    for dx, dy in ((-8, 2), (8, 2), (0, 5), (-5, -2), (5, -2)): c.line((x, y - 2), (x + dx, y + dy), 'charcoal')
    c.rect(x - 1, y - 14, 2, 12, 'slate')
    c.box(i + .22, j + .22, .56, .56, 14, 4, 'olive', 'olive_d')
    c.box(i + .22, j + .14, .56, .1, 16, 14, 'olive', 'olive_d')
def lounge(c, i, j, cush='mustard'):
    x, y = c.S(i + .5, j + .5)
    for dx, dy in ((-12, -2), (12, -2), (-6, 4), (6, 4)): c.line((x + dx * .55, y + dy * .4 - 8), (x + dx, y + dy), 'walnut')
    c.box(i + .15, j + .12, .7, .14, 10, 24, 'teak', 'teak_l')
    c.box(i + .17, j + .26, .66, .06, 12, 20, cush)
    c.box(i + .12, j + .22, .08, .62, 10, 12, 'teak')
    c.box(i + .2, j + .26, .6, .58, 10, 6, cush, grain(cush, sh(cush, .9), 20))
    c.box(i + .8, j + .22, .08, .62, 10, 12, 'teak')
def tulip(c, i, j):
    x, y = c.S(i + .5, j + .5)
    c.ell(x, y, 11, 5, 'steel_l'); c.ell(x, y - 1, 9, 4, 'linen')
    c.rect(x - 1, y - 17, 3, 16, 'linen'); c.rect(x + 1, y - 17, 1, 16, 'plaster_d')
    c.ell(x, y - 18, 16, 8, 'plaster_d'); c.ell(x, y - 20, 16, 8, 'linen')
    c.rect(x - 2, y - 26, 6, 5, 'cream'); c.rect(x - 2, y - 26, 6, 1, 'tobacco'); c.rect(x + 4, y - 25, 1, 2, 'cream')  # cup
    c.ell(x - 8, y - 20, 3, 1, 'terracotta')
def plant(c, i, j):
    x, y = c.S(i + .5, j + .5)
    for dx in (-6, 6, 0): c.line((x + dx * .5, y - 8), (x + dx, y + (2 if dx == 0 else -1)), 'brass')
    c.ell(x, y - 8, 9, 4, 'terracotta_d'); c.rect(x - 9, y - 20, 18, 12, 'terracotta'); c.rect(x + 3, y - 20, 6, 12, 'terracotta_d'); c.rect(x - 9, y - 20, 1, 12, sh('terracotta', 1.15))
    c.ell(x, y - 20, 9, 4, 'tobacco')
    for k in range(20):
        a = h(k, 7) * 6.28; r = 3 + h(k, 8) * 10; lx, ly = x + math.cos(a) * r, y - 26 - h(k, 9) * 26
        c.line((x, y - 21), (lx, ly), 'leaf_d')
    for k in range(20):
        a = h(k, 7) * 6.28; r = 3 + h(k, 8) * 10; lx, ly = int(x + math.cos(a) * r), int(y - 26 - h(k, 9) * 26)
        c.ell(lx, ly, 4, 2, 'leaf_d'); c.ell(lx - 1, ly - 1, 3, 1, 'leaf')
def cabinet(c, i, j):
    def front(a, z):
        if z % 14 == 0: return 'olive_d'
        if z % 14 == 8 and .38 < a / .6 < .62: return 'steel_l'
        if z % 14 == 11 and .42 < a / .6 < .58: return 'linen'
        return 'olive'
    c.box(i + .2, j + .15, .6, .7, 0, 44, 'olive', front, 'olive')
def bookcase(c, i, j):
    def shelves(a, z):
        u = a / .9
        if u < .04 or u > .96: return 'walnut'
        if z < 4 or z % 20 in (0, 1) or z > 61: return 'walnut_l' if z % 20 == 1 or z > 62 else 'walnut'
        sb = z // 20; zz = z % 20
        k = math.floor(u * 22 + sb * 3.7)
        if h(k, sb, 9) < .12: return 'tobacco'
        bh = 12 + int(h(k, sb) * 6)
        if zz < bh:
            bc = ['terracotta', 'olive', 'navy', 'mustard_d', 'teal', 'linen', 'rose', 'walnut_l'][int(h(k, sb, 3) * 8)]
            if zz == bh - 3 and h(k, 5) < .5: return 'brass'
            if fr(u * 22 + sb * 3.7) < .15: return sh(bc, .75)
            return bc
        return 'tobacco'
    c.box(i + .04, j + .05, .36, .9, 0, 64, 'walnut_l', 'walnut', shelves)
    x, y = c.S(i + .2, j + .3, 64); c.rect(x - 2, y - 9, 4, 9, 'teal'); c.rect(x - 3, y - 10, 6, 2, 'teal_l')  # vase
def planchest(c, i, j):
    def front(a, z):
        if z < 3: return 'olive_d'
        if z % 5 == 0: return 'olive_d'
        if z % 5 == 2 and .25 < a / .9 < .75: return 'brass'
        return 'olive'
    c.box(i + .05, j + .08, .9, .8, 0, 26, 'olive', front)
    for k, (a, b) in enumerate(((.2, .3), (.3, .55), (.55, .45))):  # rolled drawings
        x, y = c.S(i + a, j + b, 26 + 4 * (k == 2)); c.line((x - 10, y + 4), (x + 12, y - 7), 'linen', 4); c.ell(x + 12, y - 7, 2, 2, 'plaster_d')
def radiator(c, i, j):
    c.box(i + .08, j + .02, .84, .12, 4, 20, 'cream', lambda a, z: 'plaster_d' if fr(a * 18) < .4 or z in (0, 19) else 'cream', 'plaster_d')
    c.box(i + .15, j + .04, .06, .06, 0, 4, 'plaster_d'); c.box(i + .8, j + .04, .06, .06, 0, 4, 'plaster_d')
def drafting(c, i, j):
    for lx in (i + .14, i + .86):
        a, b, t = c.S(lx, j + .2), c.S(lx, j + .8), c.S(lx, j + .5, 30)
        c.line(a, t, 'slate', 2); c.line(b, t, 'charcoal', 2)
    c.line(c.S(i + .14, j + .5, 10), c.S(i + .86, j + .5, 10), 'slate', 2)
    pts = [c.S(i + .04, j + .14, 44), c.S(i + .96, j + .14, 44), c.S(i + .96, j + .86, 30), c.S(i + .04, j + .86, 30)]
    c.poly(pts, 'cream'); c.line(pts[3], pts[2], 'walnut', 2); c.line(pts[0], pts[1], 'teak')
    p = [c.S(i + .2, j + .22, 43), c.S(i + .86, j + .22, 43), c.S(i + .86, j + .74, 33), c.S(i + .2, j + .74, 33)]
    c.poly(p, 'linen')
    for k in range(1, 5):
        t = k / 5; c.line(c.S(i + .26, j + .22 + .52 * t, 43 - 10 * t), c.S(i + .8, j + .22 + .52 * t, 43 - 10 * t), 'teal_l')
    c.line(c.S(i + .45, j + .26, 42), c.S(i + .45, j + .7, 34), 'teal'); c.line(c.S(i + .65, j + .3, 42), c.S(i + .65, j + .7, 34), 'teal')
    c.line(c.S(i + .04, j + .6, 36), c.S(i + .96, j + .6, 36), 'ink'); c.line(c.S(i + .04, j + .62, 35), c.S(i + .96, j + .62, 35), 'steel_l')
    a, b, d = c.S(i + .7, j + .3, 42), c.S(i + .85, j + .3, 42), c.S(i + .85, j + .52, 38)  # set square
    c.line(a, b, 'teal'); c.line(b, d, 'teal'); c.line(d, a, 'teal')
    return lamp(c, i + .1, j + .16, 44, small=True, arm=True)
def stool(c, i, j):
    x, y = c.S(i + .5, j + .5)
    c.line((x - 6, y + 1), (x, y - 20), 'slate'); c.line((x + 6, y + 1), (x, y - 20), 'charcoal'); c.line((x, y + 4), (x, y - 20), 'slate')
    c.ell(x, y - 8, 5, 2, 'slate')
    c.ell(x, y - 20, 8, 3, 'terracotta_d'); c.ell(x, y - 22, 8, 3, 'terracotta')
def model(c, i, j):
    c.box(i + .1, j + .1, .8, .8, 0, 22, 'walnut_l', 'walnut', grain('walnut', 'tobacco'))
    c.box(i + .14, j + .14, .72, .72, 22, 2, 'plaster', 'plaster_d')
    win = lambda base: (lambda a, z: 'sky_d' if (z % 4 == 1 and fr(a * 14) < .6) else base)
    c.box(i + .2, j + .3, .6, .4, 24, 7, 'linen', win('cream'), win('plaster'))
    c.box(i + .36, j + .36, .28, .2, 31, 34, 'linen', win('linen'), win('plaster'))
    c.box(i + .22, j + .74, .08, .08, 24, 4, 'leaf', 'leaf_d'); c.box(i + .7, j + .74, .08, .08, 24, 4, 'leaf', 'leaf_d')
def coatrack(c, i, j):
    x, y = c.S(i + .5, j + .5)
    for dx, dy in ((-7, 2), (7, 2), (0, 4)): c.line((x + dx, y + dy), (x, y - 6), 'walnut')
    c.rect(x - 1, y - 62, 2, 58, 'walnut'); c.rect(x - 1, y - 62, 1, 58, 'walnut_l')
    c.rect(x - 8, y - 54, 8, 26, 'charcoal'); c.rect(x - 8, y - 54, 2, 26, sh('charcoal', 1.25)); c.rect(x - 4, y - 54, 1, 20, 'ink')
    c.rect(x - 5, y - 55, 4, 3, 'terracotta')  # scarf
    c.ell(x, y - 62, 8, 3, 'tobacco'); c.rect(x - 4, y - 68, 9, 6, 'tobacco'); c.rect(x - 4, y - 64, 9, 1, 'terracotta_d'); c.rect(x - 3, y - 68, 3, 1, sh('tobacco', 1.3))
def floorlamp(c, i, j):
    x, y = c.S(i + .5, j + .5)
    c.ell(x, y, 7, 3, 'brass'); c.rect(x, y - 66, 1, 66, 'brass')
    return lamp_shade(c, x, y - 66, 14, 12)
def lamp_shade(c, x, y, w, hh):
    x, y = int(x), int(y)
    pts = [(x - w // 2 + 3, y - hh), (x + w // 2 - 3, y - hh), (x + w // 2, y), (x - w // 2, y)]
    c.poly(pts, 'mustard'); c.line(pts[3], pts[2], 'mustard_d'); c.line(pts[1], pts[2], 'mustard_d')
    c.rect(x + w // 2 - 4, y - hh + 2, 2, hh - 3, 'mustard_d')
    if NIGHT:
        c.ed.polygon(pts, fill=150); c.ed.ellipse((x - w // 2, y - 2, x + w // 2, y + 3), fill=255)
    return (x, y + 2)
def lamp(c, i, j, z, small=False, arm=False):
    x, y = c.S(i, j, z)
    c.ell(x, y, 4, 2, 'brass')
    if arm: c.line((x, y), (x + 6, y - 14), 'brass'); c.line((x + 6, y - 14), (x + 12, y - 6), 'brass'); return lamp_shade(c, x + 12, y - 4, 8, 6)
    c.line((x, y), (x + 3, y - 10), 'brass'); c.line((x + 3, y - 10), (x - 1, y - 14), 'brass')
    return lamp_shade(c, x - 2, y - 9, 10, 6)

# --- the office ----------------------------------------------------------------------
W, H = 8, 6
def office(evening=False):
    global NIGHT; NIGHT = evening
    c = Canvas(520, 380, 6 * TW + 34, 124)
    T = .18
    c.faceY(0, W, H, -8, 0, lambda a, b: 'walnut', 1.0); c.faceX(0, H, W, -8, 0, lambda a, b: 'tobacco', 1.0)
    sunlit = lambda x, y: (not NIGHT) and y < 3.4 and .14 < fr(x - y * .45) < .86 and 0 < x - y * .45 < W
    c.floor(0, 0, W, H, parquet, ao=True, sun=sunlit)
    c.floor(2, 2, 6, 4, rug(2, 2, 6, 4), sun=sunlit)
    c.faceY(0, W, 0, 0, WALL, window, .96)
    c.faceX(0, H, 0, 0, WALL, wall_left(H), .9)
    c.faceX(-T, 0, W, 0, WALL, lambda a, z: 'plaster_d', .7); c.faceY(-T, 0, H, 0, WALL, lambda a, z: 'plaster_d', .8)
    cap = [c.S(-T, -T, WALL), c.S(W, -T, WALL), c.S(W, 0, WALL), c.S(0, 0, WALL), c.S(0, H, WALL), c.S(-T, H, WALL)]
    c.poly(cap, 'walnut_l'); c.line(c.S(0, H, WALL), c.S(0, 0, WALL), 'walnut'); c.line(c.S(0, 0, WALL), c.S(W, 0, WALL), 'walnut')
    lights = []
    items = [
        (0, 0, cabinet, ()), (1, 0, planchest, ()), (2, 0, drafting, ()), (3, 1, stool, ()),
        (4, 0, radiator, ()), (5, 0, radiator, ()), (6, 0, radiator, ()), (7, 0, plant, ()),
        (0, 1, bookcase, ()), (0, 2, bookcase, ()), (0, 3, coatrack, ()),
        (4, 1, swivel, ()), (4, 2, desk, ()), (7, 2, model, ()), (7, 3, floorlamp, ()),
        (5, 4, lounge, ('mustard',)), (6, 4, tulip, ()), (7, 4, lounge, ('terracotta',)), (0, 5, plant, ()),
    ]
    people = [(2.5, 1.3, 'nick'), (1.4, 4.4, 'dee')]
    seq = [(i + j + .5, 0, (i, j, fn, a)) for i, j, fn, a in items] + [(p[0] + p[1], 1, p) for p in people]
    for _, kind, it in sorted(seq, key=lambda q: (q[0], q[1])):
        if kind == 0:
            i, j, fn, a = it
            small = fn in (stool, coatrack, floorlamp, plant, tulip)
            sh_ = None if fn is radiator else (i + .3, j + .3, .4, .4) if small else (i + .1, j + .1, .8, .8)
            r = c.obj(fn, i, j, *a, shadow=sh_)
            if fn is floorlamp: lights.append((r, 150, (1.0, .78, .42), 1.0))
            if fn is drafting: lights.append((r, 80, (1.0, .82, .5), .7))
        else:
            x, y, who = it
            c.obj(lambda L: person(L, *L.S(x, y), LOOK[who]), shadow=(x - .2, y - .2, .4, .4))
    lights.append((c.S(4.16, 2.3, 32), 125, (1.0, .82, .5), .95))
    return light(c, lights)

def light(c, lights):
    base = np.array(c.im.convert('RGB')).astype(float)
    A = np.array(c.im.split()[3]) > 0
    hh, w = base.shape[:2]
    Y, X = np.mgrid[0:hh, 0:w]
    bay = np.array(BAYER)[Y % 4, X % 4] / 16
    if not NIGHT:
        sun = np.array(c.sun.filter(ImageFilter.GaussianBlur(1.2))).astype(float) / 255
        sun *= (np.array(c.cover) == 0)
        sun = np.floor(sun * 3 + bay) / 3
        rgb = base * (.96 + sun[..., None] * np.array([.2, .15, .06]))
        sky = np.all(base == np.array(C['sky']), -1) | np.all(base == np.array(C['sky_d']), -1)
        bloom = np.array(Image.fromarray((sky * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(7))).astype(float) / 255
        bloom = np.floor(bloom * 5 + bay) / 5
        rgb = rgb + bloom[..., None] * np.array([40, 38, 30])
    else:
        L = np.zeros_like(base) + np.array([.30, .31, .46])
        for (sx, sy), rad, colr, st in lights:
            d = np.sqrt((X - sx) ** 2 + ((Y - sy) * 1.7) ** 2) / rad
            f = np.clip(1 - d, 0, 1) ** 1.5 * st
            f = np.floor(f * 7 + bay) / 7
            L += f[..., None] * np.array(colr)
        rgb = base * L
        lit = np.all(base == np.array(LIT), -1)
        emit = np.maximum(np.array(c.emit).astype(float) / 255, lit * .8)
        rgb[emit > 0] = np.maximum(rgb[emit > 0], base[emit > 0] * 1.08)
        e = Image.fromarray((emit * 255).astype(np.uint8))
        b1 = np.array(e.filter(ImageFilter.GaussianBlur(3))).astype(float) / 255
        b2 = np.array(e.filter(ImageFilter.GaussianBlur(12))).astype(float) / 255
        glow = np.floor(np.clip(b1 * .9 + b2 * 1.6, 0, 1) * 6 + bay) / 6
        rgb = rgb + glow[..., None] * np.array([150, 105, 45])
    rgb = np.clip(rgb, 0, 255).astype(np.uint8)
    out = Image.new('RGB', (w, hh), col('cream')); out.paste(Image.fromarray(rgb), mask=Image.fromarray((A * 255).astype(np.uint8)))
    return out.crop((0, 4, w, hh - 6))

# --- the sheet -------------------------------------------------------------------
FONT = ImageFont.load_default()
def label(img, x, y, t, c='tobacco'): ImageDraw.Draw(img).text((x, y), t, fill=col(c), font=FONT)
def flat(c):
    out = Image.new('RGB', c.im.size, col('cream')); out.paste(c.im, mask=c.im.split()[3]); return out

def sheet():
    global NIGHT; NIGHT = False
    Wd = 1100; img = Image.new('RGB', (Wd, 1280), col('cream'))
    d = ImageDraw.Draw(img)
    label(img, 20, 12, 'FLOOR 22  -  ART CONCEPT v2  -  cell 64x32, floor tiles 2x2, furniture 1x1, walls 1x3 (96 px), people 44 px', 'terracotta_d')
    for i, (k, v) in enumerate(PAL.items()):
        x, y = 20 + (i % 16) * 66, 34 + (i // 16) * 30
        d.rectangle((x, y, x + 60, y + 14), col(k)); label(img, x, y + 16, k)
    label(img, 20, 100, 'FLOORS: each tile covers 2x2 cells (4x4 cells shown)')
    fl = [('oak basketweave: offices', parquet), ('rug, one starburst per tile', rug(0, 0, 4, 4)), ('flecked lino: drafting room', lino('plaster', ['teal', 'terracotta', 'tobacco'])),
          ('olive lino: typing pool', lino('olive', ['plaster_d', 'olive_d', 'mustard'])), ('terrazzo: lobbies', terrazzo), ('check lino: pantry, kitchen', checks)]
    for n, (name, t) in enumerate(fl):
        c = Canvas(260, 132, 130, 2); c.floor(0, 0, 4, 4, t)
        x, y = 20 + (n % 4) * 268, 116 + (n // 4) * 150
        img.paste(flat(c), (x, y)); label(img, x + 4, y + 132, name)
    label(img, 560, 266, 'WALLS: panels 1 cell wide, 3 cells high')
    for n, f in enumerate([plaster, window, wall_left(6)]):
        c = Canvas(90, 140, 4, 120)
        if n < 2: c.faceY(0, 1, 0, 0, WALL, f, .96)
        else: c.faceY(0, 1, 0, 0, WALL, lambda a, z: f(a + 4, z), .96)
        img.paste(flat(c), (560 + n * 100, 280))
    label(img, 20, 430, 'FURNITURE: every piece fits one cell (grid shown)')
    pieces = [(cabinet, 'file'), (planchest, 'plan chest'), (drafting, 'drafting table'), (stool, 'stool'), (bookcase, 'bookcase'), (desk, 'desk'), (swivel, 'desk chair'),
              (lounge, 'lounge chair'), (tulip, 'tulip table'), (plant, 'rubber plant'), (model, 'model'), (coatrack, 'coat rack'), (floorlamp, 'floor lamp'), (radiator, 'radiator')]
    for n, (fn, name) in enumerate(pieces):
        c = Canvas(140, 140, 70, 98)
        c.floor(0, 0, 1, 1, lambda x, y: 'plaster_d' if min(x, y, 1 - x, 1 - y) < .02 else 'plaster')
        c.obj(fn, 0, 0, shadow=(.1, .1, .8, .8))
        x, y = 20 + (n % 7) * 150, 446 + (n // 7) * 160
        img.paste(flat(c), (x, y)); label(img, x + 40, y + 142, name)
    label(img, 20, 776, 'THE CAST')
    c = Canvas(1060, 70, 0, 0)
    for n, (k, L) in enumerate(LOOK.items()): person(c, 40 + n * 92, 58, L)
    outline(c.im)
    img.paste(flat(c), (20, 790))
    for n, k in enumerate(LOOK): label(img, 40 + n * 92, 862, k)
    label(img, 20, 886, "NICK'S OFFICE ON 21: day, and evening with the lamps on")
    img.paste(office(False), (20, 900)); img.paste(office(True), (560, 900))
    img.save(OUT / 'concept.png')

if __name__ == '__main__':
    sheet()
    for ev, n in ((False, 'day'), (True, 'evening')):
        im = office(ev); im.resize((im.width * 2, im.height * 2), Image.NEAREST).save(OUT / f'office-{n}@2x.png')
