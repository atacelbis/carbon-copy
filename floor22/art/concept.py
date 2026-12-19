"""FLOOR 22 | Art concept v3. Civilian mid-century pixel art, at game scale.

Same grid rules as v2, drawn at a smaller cell and with less detail:
- one cell is a 2:1 diamond, 40x20 or 32x16 (set_scale);
- floor tiles cover 2x2 cells; furniture fits in one 1x1 cell;
- a wall panel is one cell wide and three cell heights high;
- people are about 0.7 of a wall cell-height pair (28 px at 40x20, 22 px at 32x16).

Light from the top left; every object has a 1 px outline and a soft contact
shadow; lamps glow in the evening. Run: python3 art/concept.py
"""
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from pathlib import Path
import math
import numpy as np

OUT = Path(__file__).parent
PAL = {
 'ink':'2b2420','tobacco':'4a3426','walnut':'6b4430','walnut_l':'8a5a3c',
 'teak':'a86f45','teak_l':'c48a58','oak':'d3a66e','oak_l':'e2bf88',
 'linen':'f7f0dc','cream':'f1e6cc','plaster':'e6d6b4','plaster_d':'cdb994',
 'mustard':'d4a23c','mustard_d':'a87c26','olive':'7d7a3a','olive_d':'5a5a2c',
 'terracotta':'b8573a','terracotta_d':'8c3f2a','rose':'c97a6a',
 'teal':'3f8a84','teal_l':'6fb3a8','sky':'cfe3e0','sky_d':'9fc2c8',
 'steel':'8c949a','steel_l':'bfc1bb','slate':'5a6470',
 'leaf':'6a9a4a','leaf_d':'3e6234','brass':'c9962d','navy':'2f3a4f','charcoal':'3f3d40',
}
C = {k: tuple(bytes.fromhex(v)) for k, v in PAL.items()}
def col(c):
    if isinstance(c, str): return C[c] if c in C else tuple(bytes.fromhex(c))
    return tuple(c[:3])
def sh(c, f): return tuple(max(0, min(255, int(v * f))) for v in col(c))
def c4(c): return col(c) + (255,)
def h(*a):
    n = 0
    for v in a: n = (n * 73856093) ^ (int(v * 1000003) & 0xffffffff)
    n = ((n ^ (n >> 13)) * 1274126177) & 0xffffffff
    return (n ^ (n >> 16)) / 2**32
fr = lambda v: v - math.floor(v)
BAYER = ((0, 8, 2, 10), (12, 4, 14, 6), (3, 11, 1, 9), (15, 7, 13, 5))
def dith(v, x, y, n): return math.floor(v * n + BAYER[y % 4][x % 4] / 16) / n
LIT = (246, 206, 128)
FACE = {'left': .86, 'right': .70}
NIGHT = False
EDGES = True

# --- scale ------------------------------------------------------------------
TW = TH = UNIT = WALL = 0; K = 1.0
def set_scale(cell_w):
    """cell_w: width of one cell's diamond in px (64, 40, 32...)."""
    global TW, TH, UNIT, WALL, K
    TW, TH, K = cell_w / 2, cell_w / 4, cell_w / 64
    UNIT = round(cell_w / 2); WALL = 3 * UNIT
def P(n): return max(1, round(n * K))  # a size drawn at the 64 px design, at this scale
PX = lambda: 1 / (2 * TW)  # one screen pixel, in cells, roughly

# --- canvas -----------------------------------------------------------------
class Canvas:
    def __init__(s, w, hgt, ox, oy, main=None):
        s.w, s.h, s.ox, s.oy = w, hgt, ox, oy
        s.im = Image.new('RGBA', (w, hgt), (0, 0, 0, 0)); s.px = s.im.load(); s.d = ImageDraw.Draw(s.im)
        s.main = main or s
        if main is None:
            s.emit = Image.new('L', (w, hgt), 0); s.sun = Image.new('L', (w, hgt), 0); s.cover = Image.new('L', (w, hgt), 0)
        s.ed = ImageDraw.Draw(s.main.emit)
    def S(s, x, y, z=0): return (round(s.ox + (x - y) * TW), round(s.oy + (x + y) * TH - z))
    def put(s, x, y, c, f=1.0):
        if c is None or not (0 <= x < s.w and 0 <= y < s.h): return
        s.px[x, y] = (sh(c, f) if f != 1 else col(c)) + (255,)
    def rect(s, x, y, w, hh, c):
        if w > 0 and hh > 0: s.d.rectangle((x, y, x + w - 1, y + hh - 1), c4(c))
    def ell(s, cx, cy, rx, ry, c): s.d.ellipse((cx - rx, cy - ry, cx + rx - 1, cy + max(ry, 1) - 1), c4(c))
    def line(s, a, b, c): s.d.line((a, b), c4(c), 1)
    def poly(s, pts, c): s.d.polygon(pts, c4(c))
    def floor(s, x0, y0, x1, y1, tex, z=0, f=1.0, ao=False, sun=None):
        xs = [s.S(x, y, z) for x in (x0, x1) for y in (y0, y1)]
        sp = s.main.sun.load() if sun else None
        for sy in range(min(p[1] for p in xs) - 1, max(p[1] for p in xs) + 2):
            for sx in range(min(p[0] for p in xs) - 1, max(p[0] for p in xs) + 2):
                a = (sx + .5 - s.ox) / TW; b = (sy + .5 - s.oy + z) / TH
                x, y = (a + b) / 2, (b - a) / 2
                if not (x0 <= x < x1 and y0 <= y < y1): continue
                k = f
                if ao:
                    e = min(x - x0, y - y0)
                    if e < .3: k *= .8 + .2 * dith(e / .3, sx, sy, 3)
                s.put(sx, sy, tex(x, y), k)
                if sp and 0 <= sx < s.w and 0 <= sy < s.h and sun(x, y): sp[sx, sy] = 255
    def faceY(s, x0, x1, Y, z0, z1, tex, f=FACE['left']):
        for sx in range(s.S(x0, Y)[0], s.S(x1, Y)[0]):
            x = (sx + .5 - s.ox) / TW + Y; base = s.oy + (x + Y) * TH
            for z in range(z0, z1): s.put(sx, int(base - z - .5), tex(x - x0, z - z0), f)
    def faceX(s, y0, y1, X, z0, z1, tex, f=FACE['right']):
        for sx in range(s.S(X, y1)[0], s.S(X, y0)[0]):
            y = X - (sx + .5 - s.ox) / TW; base = s.oy + (X + y) * TH
            for z in range(z0, z1): s.put(sx, int(base - z - .5), tex(y - y0, z - z0), f)
    def box(s, x, y, w, d, z, hh, top, left=None, right=None):
        t = lambda c: c if callable(c) else (lambda *_: c)
        left = top if left is None else left; right = left if right is None else right
        s.faceY(x, x + w, y + d, z, z + hh, t(left)); s.faceX(y, y + d, x + w, z, z + hh, t(right))
        s.floor(x, y, x + w, y + d, t(top), z + hh)
        if EDGES and hh >= 3:
            s.edge(s.S(x, y + d, z + hh), s.S(x + w, y + d, z + hh), 1.18)
            s.edge(s.S(x + w, y + d, z + hh), s.S(x + w, y, z + hh), 1.1)
            s.edge(s.S(x + w, y + d, z + hh - 1), s.S(x + w, y + d, z), .72)
    def edge(s, a, b, f):
        n = max(abs(b[0] - a[0]), abs(b[1] - a[1]), 1)
        for k in range(n + 1):
            x, y = round(a[0] + (b[0] - a[0]) * k / n), round(a[1] + (b[1] - a[1]) * k / n)
            if 0 <= x < s.w and 0 <= y < s.h:
                r, g, bb, al = s.px[x, y]
                if al: s.px[x, y] = (min(255, int(r * f)), min(255, int(g * f)), min(255, int(bb * f)), al)
    def shadow(s, x, y, w, d, k=.66, m=.26):
        px = s.im.load()
        xs = [s.S(a, b) for a in (x - m, x + w + m) for b in (y - m, y + d + m)]
        for sy in range(min(p[1] for p in xs), max(p[1] for p in xs) + 1):
            for sx in range(min(p[0] for p in xs), max(p[0] for p in xs) + 1):
                if not (0 <= sx < s.w and 0 <= sy < s.h): continue
                a = (sx + .5 - s.ox) / TW; b = (sy + .5 - s.oy) / TH
                wx, wy = (a + b) / 2, (b - a) / 2
                dd = math.hypot(max(x - wx, 0, wx - x - w), max(y - wy, 0, wy - y - d))
                if dd >= m: continue
                f = k + (1 - k) * dith(dd / m, sx, sy, 3)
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

# --- floors: tiles cover 2x2 cells, few pixels of texture ---------------------------
def seam(v, n=1.0): return fr(v) < n * PX() * .5
def parquet(x, y):  # basketweave, four strips per 2x2 square
    tx, ty = math.floor(x / 2), math.floor(y / 2); u, v = fr(x / 2), fr(y / 2)
    if seam(x / 2) or seam(y / 2, 2): return 'teak'
    a = u if (tx + ty) % 2 else v
    if fr(a * 4) < PX() * 4: return 'teak_l'
    return 'oak' if h(tx, ty, math.floor(a * 4)) < .55 else 'oak_l'
def rug(x0, y0, x1, y1):
    def t(x, y):
        e = min(x - x0, x1 - x, y - y0, y1 - y)
        if e < .14: return 'mustard'
        if e < .2: return 'cream'
        u, v = fr((x - x0) / 2) * 2 - 1, fr((y - y0) / 2) * 2 - 1
        r = abs(u) + abs(v)
        if r < .22: return 'mustard'
        if .5 < r < .62: return 'rose'
        return 'terracotta'
    return t
def lino(base, fl):
    def t(x, y):
        if seam(x / 2) or seam(y / 2, 2): return sh(base, .88)
        r = h(math.floor(x * 2 * TW / 2), math.floor(y * 2 * TW / 2))
        return fl[int(r * 997) % len(fl)] if r < .02 else base
    return t
def terrazzo(x, y):
    if seam(x / 2) or seam(y / 2, 2): return 'brass'
    r = h(math.floor(x * TW / 3), math.floor(y * TW / 3))
    return ['plaster_d', 'terracotta', 'teal_l'][int(r * 1e4) % 3] if r < .1 else 'plaster'
def checks(x, y):
    u, v = fr(x / 2), fr(y / 2)
    return 'cream' if (u < .5) == (v < .5) else 'terracotta'

# --- walls: one cell wide, three cell heights high ------------------------------
def wainscot(t, z):
    w = WALL / 3
    if z < max(2, w * .15): return 'walnut'
    if z < w * .9: return 'walnut_l' if seam(t * 2, 1.5) else 'teak'
    if z < w: return 'walnut_l'
    return None
def plaster(t, z):
    return wainscot(t, z) or ('plaster_d' if z >= WALL - max(2, P(4)) or seam(t) else 'plaster')
def window(t, z, open_=.5):
    w = wainscot(t, z)
    if w: return w
    if z >= WALL - max(2, P(4)): return 'plaster_d'
    u = fr(t); lo, hi = WALL * .4, WALL * .9
    if z < lo or z >= hi: return 'plaster'
    if z < lo + 1 or z >= hi - 1 or u < .09 or u > .91: return 'walnut'
    tr = WALL * .78
    if tr <= z < tr + 1: return 'walnut'
    if z >= tr: return 'navy' if NIGHT else 'sky'
    top = lo + (tr - lo) * open_
    if z > top: return 'linen' if (z - int(top)) % 2 else 'plaster_d'
    bh = WALL * (.62 + .05 * (math.floor(t) % 2))  # the hotel across the street, in brick
    if z < bh:
        if (z % 4 in (1, 2)) and .25 < fr(u * 2.5) < .6:
            if NIGHT: return LIT if h(math.floor(t * 2.5 + u * 2.5), z // 4) < .45 else 'ink'
            return 'navy'
        return 'charcoal' if NIGHT else 'teak'
    return 'navy' if NIGHT else 'sky'
def wall_left(t, z):
    if 4.15 < t < 4.85 and z < WALL * .76:  # door with a frosted pane
        if t < 4.2 or t > 4.8 or z > WALL * .72: return 'walnut'
        if 4.32 < t < 4.68 and WALL * .45 < z < WALL * .65: return 'sky'
        if 4.23 < t < 4.28 and abs(z - WALL * .37) < 1: return 'brass'
        return 'teak'
    if 5.22 < t < 5.78 and WALL * .5 < z < WALL * .82:  # a framed elevation
        if t < 5.26 or t > 5.74 or z < WALL * .53 or z > WALL * .79: return 'walnut'
        return 'teal_l' if (abs(t - 5.5) < .02 or abs(z - WALL * .6) < 1) else 'linen'
    if abs(t - 3.5) < .1 and abs(z - WALL * .8) < P(6):  # clock
        return 'brass' if abs(z - WALL * .8) >= P(6) - 1 or abs(t - 3.5) > .08 else 'linen'
    return plaster(t, z)

# --- people: drawn for the size, not scaled -----------------------------------------
LOOK = {
 'nick':    dict(suit='navy', skin='f0c4a0', hair='tobacco', style='short', tie='mustard'),
 'pruitt':  dict(suit='charcoal', skin='e6b99c', hair='d8d4cc', style='bald', tie='navy', glasses=1),
 'hensley': dict(suit='6b5a3f', skin='e0aa84', hair='2a1c12', style='short', tie='mustard'),
 'dee':     dict(suit='rose', skirt='charcoal', skin='d9a07a', hair='1e1410', style='bouffant'),
 'margaret':dict(suit='8fb0c8', skirt='slate', skin='ecc3a6', hair='9a9284', style='bun', glasses=1),
 'frank':   dict(suit='linen', trousers='7a6a52', skin='e2ae8a', hair='3a2a1e', style='short', tie='terracotta'),
 'ruth':    dict(suit='8fa07a', skirt='7a5a3a', skin='e8b894', hair='8a4428', style='bob'),
 'arthur':  dict(suit='7a6a5a', skin='e6c0a0', hair='7a5a3a', style='short', turtle='charcoal', glasses=1),
 'teddy':   dict(suit='9a9a94', skin='f0c4a0', hair='d8b060', style='short', tie='navy'),
 'lou':     dict(suit='7a2e2e', skin='b07a52', hair='2a2a2a', style='cap'),
 'hattie':  dict(suit='c98a9a', skirt='c98a9a', skin='f0ccb0', hair='d6d0c6', style='bun'),
}
def person(s, cx, fy, L):
    if K >= .8: return person_big(s, cx, fy, L)
    return person_small(s, cx, fy, L)
def person_big(s, cx, fy, L):
    """About 40 px at a 56x28 cell: a big head and a chunky body, three-quarter view."""
    R, Pt = s.rect, s.put
    skin, hair, suit = col(L['skin']), col(L['hair']), col(L['suit'])
    sd, kd = sh(suit, .74), sh(skin, .84)
    # legs and shoes (11 px)
    if 'skirt' in L:
        sk = col(L['skirt'])
        R(cx - 4, fy - 6, 3, 5, skin); R(cx + 1, fy - 6, 3, 5, kd)
        R(cx - 6, fy - 13, 12, 7, sk); R(cx + 1, fy - 13, 5, 7, sh(sk, .78))
    else:
        tr = col(L.get('trousers', L['suit']))
        R(cx - 5, fy - 12, 5, 11, tr); R(cx + 1, fy - 12, 5, 11, sh(tr, .74)); R(cx, fy - 12, 1, 6, sh(tr, .6))
    R(cx - 6, fy - 2, 6, 2, 'ink'); R(cx + 1, fy - 2, 5, 2, 'ink'); R(cx - 5, fy - 2, 2, 1, 'charcoal')
    # torso (13 px)
    yt = fy - 25
    R(cx - 7, yt, 14, 13, suit); R(cx + 2, yt, 5, 13, sd); R(cx - 7, yt, 1, 13, sh(suit, 1.12))
    if L.get('turtle'): R(cx - 2, yt, 4, 13, col(L['turtle']))
    elif 'tie' in L:
        R(cx - 2, yt, 4, 6, 'linen'); R(cx - 1, yt + 1, 2, 7, col(L['tie'])); Pt(cx - 3, yt, sh(suit, 1.15)); Pt(cx + 2, yt, sd)
    elif 'skirt' in L: R(cx - 2, yt, 4, 2, 'linen')
    else: R(cx - 2, yt, 4, 3, sh(suit, 1.1)); R(cx - 1, yt + 3, 1, 8, 'brass')
    # arms
    R(cx - 9, yt + 1, 2, 10, sh(suit, 1.04)); R(cx + 7, yt + 1, 2, 10, sh(suit, .66))
    R(cx - 9, yt + 11, 2, 2, skin); R(cx + 7, yt + 11, 2, 2, kd)
    # head (13 px): big, as Habbo draws it
    yh = yt - 13
    R(cx - 2, yt - 1, 4, 1, kd)
    R(cx - 6, yh, 12, 12, skin); R(cx + 3, yh + 1, 3, 11, kd); R(cx - 7, yh + 3, 1, 6, skin); R(cx + 6, yh + 4, 1, 4, kd)
    ey = yh + 6
    if L.get('glasses'):
        R(cx - 5, ey - 1, 4, 3, 'ink'); R(cx, ey - 1, 4, 3, 'ink'); R(cx - 4, ey, 2, 1, 'linen'); R(cx + 1, ey, 2, 1, 'linen'); R(cx - 1, ey, 1, 1, 'ink')
    else:
        R(cx - 4, ey, 1, 2, 'ink'); R(cx + 1, ey, 1, 2, 'ink')
    R(cx - 2, ey + 4, 3, 1, sh(skin, .7))
    st = L['style']; hd = sh(hair, .78)
    if st == 'bald': R(cx - 7, yh + 4, 2, 4, hair); R(cx + 5, yh + 4, 2, 4, hd); R(cx - 4, yh, 6, 1, sh(skin, 1.06))
    elif st == 'cap': R(cx - 7, yh - 3, 14, 5, suit); R(cx + 2, yh - 3, 5, 5, sd); R(cx - 7, yh + 1, 14, 1, 'brass'); R(cx - 8, yh + 2, 9, 1, 'ink')
    elif st == 'bun': R(cx - 7, yh - 1, 14, 4, hair); R(cx - 7, yh + 3, 2, 4, hair); R(cx - 2, yh - 5, 5, 4, hair); R(cx + 3, yh - 1, 4, 4, hd)
    elif st == 'bob': R(cx - 7, yh - 2, 14, 5, hair); R(cx - 8, yh + 2, 3, 9, hair); R(cx + 5, yh + 2, 3, 9, hd); R(cx - 4, yh + 3, 5, 1, hair)
    elif st == 'bouffant': R(cx - 7, yh - 5, 14, 8, hair); R(cx - 8, yh, 3, 10, hair); R(cx + 5, yh, 3, 10, hd); R(cx - 4, yh - 6, 8, 1, hair); R(cx - 4, yh - 4, 3, 1, sh(hair, 1.9))
    else: R(cx - 7, yh - 2, 14, 5, hair); R(cx - 7, yh + 3, 2, 3, hair); R(cx + 2, yh - 2, 5, 4, hd); R(cx - 5, yh + 3, 4, 1, hair)
def person_small(s, cx, fy, L):
    """Height follows the scale: 28 px at 40x20, 22 px at 32x16."""
    R, Pt = s.rect, s.put
    Hh = round(44 * K)
    skin, hair, suit = col(L['skin']), col(L['hair']), col(L['suit'])
    bw = max(5, round(Hh * .28)) | 0; bw += bw % 2  # even body width
    hw = bw - 2                                      # head width
    leg = round(Hh * .36); tor = round(Hh * .33); hd = max(4, round(Hh * .2))
    x0 = cx - bw // 2
    ytor = fy - leg - tor; yhd = ytor - 1 - hd
    if 'skirt' in L:
        sk = col(L['skirt'])
        R(x0 + 1, fy - leg // 2, 1, leg // 2, sh(skin, .9)); R(x0 + bw - 2, fy - leg // 2, 1, leg // 2, sh(skin, .8))
        R(x0, fy - leg, bw, leg - leg // 2, sk); R(x0 + bw // 2, fy - leg, bw - bw // 2, leg - leg // 2, sh(sk, .8))
    else:
        tr = col(L.get('trousers', L['suit']))
        R(x0 + 1, fy - leg, bw // 2 - 1, leg, tr); R(x0 + bw // 2, fy - leg, bw // 2 - 1, leg, sh(tr, .75))
    R(x0, fy - 1, bw // 2, 1, 'ink'); R(x0 + bw // 2, fy - 1, bw // 2, 1, 'ink')
    R(x0, ytor, bw, tor, suit); R(x0 + bw // 2 + 1, ytor, bw - bw // 2 - 1, tor, sh(suit, .74))
    mid = cx - 1 if bw % 2 == 0 else cx
    if L.get('turtle'): R(mid, ytor, 2, tor, col(L['turtle']))
    elif 'tie' in L: R(mid, ytor, 2, max(2, tor // 2), 'linen'); R(mid, ytor + 1, 1, max(2, tor // 2), col(L['tie']))
    R(x0 - 1, ytor + 1, 1, tor - 2, sh(suit, 1.05)); R(x0 + bw, ytor + 1, 1, tor - 2, sh(suit, .65))
    R(x0 - 1, ytor + tor - 1, 1, 1, skin); R(x0 + bw, ytor + tor - 1, 1, 1, sh(skin, .85))
    R(cx - hw // 2, yhd, hw, hd, skin); R(cx - hw // 2 + hw - 1, yhd, 1, hd, sh(skin, .86))
    ey = yhd + hd // 2
    if L.get('glasses'): R(cx - hw // 2, ey, hw, 1, 'ink')
    else: Pt(cx - hw // 2 + 1, ey, 'ink'); Pt(cx + hw // 2 - 2, ey, 'ink')
    st = L['style']; top = yhd - 1
    if st == 'bald': R(cx - hw // 2, yhd + 1, 1, 2, hair); R(cx + hw // 2 - 1, yhd + 1, 1, 2, hair)
    elif st == 'cap': R(cx - hw // 2 - 1, top - 1, hw + 2, 2, suit); R(cx - hw // 2 - 1, top + 1, hw + 1, 1, 'brass')
    elif st == 'bun': R(cx - hw // 2, top, hw, 2, hair); R(cx - 1, top - 2, 2, 2, hair)
    elif st == 'bob': R(cx - hw // 2 - 1, top, hw + 2, 2, hair); R(cx - hw // 2 - 1, top + 2, 1, hd - 1, hair); R(cx + hw // 2, top + 2, 1, hd - 1, sh(hair, .8))
    elif st == 'bouffant': R(cx - hw // 2 - 1, top - 1, hw + 2, 3, hair); R(cx - hw // 2 - 1, top + 2, 1, hd - 1, hair); R(cx + hw // 2, top + 2, 1, hd - 1, sh(hair, .8))
    else: R(cx - hw // 2, top, hw, 2, hair); R(cx - hw // 2, top + 2, 1, 1, hair)

# --- furniture: one cell each, sizes from the 64 px design scaled with P() -------------
def desk(c, i, j):
    for ly in (j + .2, j + .74): c.box(i + .1, ly, .06, .06, 0, P(22), 'brass')
    c.box(i + .6, j + .16, .32, .68, 0, P(22), 'walnut', lambda a, z: 'tobacco' if z == P(11) else 'walnut')
    c.box(i + .04, j + .1, .92, .8, P(22), max(2, P(3)), 'walnut_l', 'teak', 'walnut')
    z = P(22) + max(2, P(3))
    c.floor(i + .3, j + .32, i + .66, j + .72, lambda x, y: 'olive', z)
    lamp(c, i + .2, j + .3, z)
    x, y = c.S(i + .8, j + .35, z); c.rect(x - P(5), y - P(5), P(10), P(5), 'ink')
def swivel(c, i, j):
    x, y = c.S(i + .5, j + .5)
    c.line((x - P(8), y), (x + P(8), y), 'charcoal'); c.rect(x, y - P(14), 1, P(14), 'slate')
    c.box(i + .22, j + .22, .56, .56, P(14), P(4), 'olive', 'olive_d')
    c.box(i + .22, j + .14, .56, .1, P(16), P(14), 'olive', 'olive_d')
def lounge(c, i, j, cush='mustard'):
    x, y = c.S(i + .5, j + .5)
    for dx in (-1, 1): c.line((x + dx * P(7), y - P(8)), (x + dx * P(12), y), 'walnut')
    c.box(i + .15, j + .12, .7, .16, P(10), P(24), 'teak', 'teak_l')
    c.box(i + .12, j + .24, .08, .6, P(10), P(12), 'teak')
    c.box(i + .2, j + .28, .6, .56, P(10), P(7), cush)
    c.box(i + .8, j + .24, .08, .6, P(10), P(12), 'teak')
def tulip(c, i, j):
    x, y = c.S(i + .5, j + .5)
    c.ell(x, y, P(10), P(5), 'steel_l'); c.rect(x - 1, y - P(17), 2, P(17), 'linen')
    c.ell(x, y - P(18), P(16), P(8), 'plaster_d'); c.ell(x, y - P(20), P(16), P(8), 'linen')
def plant(c, i, j):
    x, y = c.S(i + .5, j + .5)
    c.rect(x - P(8), y - P(14), P(16), P(14), 'terracotta'); c.rect(x + P(3), y - P(14), P(5), P(14), 'terracotta_d')
    for k in range(7 if K < .8 else 12):
        a = h(k, 7) * 6.28; r = P(3 + h(k, 8) * 9); lx, ly = int(x + math.cos(a) * r), int(y - P(20) - h(k, 9) * P(24))
        c.ell(lx, ly, P(5), P(3), 'leaf_d'); c.ell(lx - 1, ly - 1, P(4), P(2), 'leaf')
def cabinet(c, i, j):
    hgt = P(44)
    c.box(i + .2, j + .15, .6, .7, 0, hgt, 'olive', lambda a, z: 'olive_d' if z % (hgt // 3) == 0 else ('steel_l' if z % (hgt // 3) == hgt // 6 and .4 < a / .6 < .6 else 'olive'), 'olive')
def bookcase(c, i, j):
    hgt = P(64); sh_ = hgt // 3
    def shelves(a, z):
        u = a / .9
        if u < .06 or u > .94 or z % sh_ in (0,) or z >= hgt - 1: return 'walnut'
        k = math.floor(u * 9 + (z // sh_) * 2.3)
        if z % sh_ > sh_ * (.6 + .3 * h(k, z // sh_)): return 'tobacco'
        return ['terracotta', 'olive', 'navy', 'mustard_d', 'teal', 'linen'][int(h(k, z // sh_, 3) * 6)]
    c.box(i + .04, j + .05, .36, .9, 0, hgt, 'walnut_l', 'walnut', shelves)
def planchest(c, i, j):
    hgt = P(26)
    c.box(i + .05, j + .08, .9, .8, 0, hgt, 'olive', lambda a, z: 'olive_d' if z % max(3, P(6)) == 0 else 'olive')
    x, y = c.S(i + .3, j + .45, hgt); c.line((x - P(10), y + P(4)), (x + P(12), y - P(7)), 'linen'); c.line((x - P(10), y + P(4) - 1), (x + P(12), y - P(7) - 1), 'linen')
def radiator(c, i, j):
    c.box(i + .08, j + .02, .84, .12, P(4), P(20), 'cream', lambda a, z: 'plaster_d' if fr(a * 9) < .4 else 'cream', 'plaster_d')
def drafting(c, i, j):
    for lx in (i + .14, i + .86):
        a, b, t = c.S(lx, j + .2), c.S(lx, j + .8), c.S(lx, j + .5, P(30))
        c.line(a, t, 'slate'); c.line(b, t, 'charcoal')
    pts = [c.S(i + .04, j + .14, P(44)), c.S(i + .96, j + .14, P(44)), c.S(i + .96, j + .86, P(30)), c.S(i + .04, j + .86, P(30))]
    c.poly(pts, 'cream'); c.line(pts[3], pts[2], 'walnut')
    c.line(c.S(i + .3, j + .4, P(40)), c.S(i + .8, j + .4, P(40)), 'teal_l'); c.line(c.S(i + .3, j + .6, P(36)), c.S(i + .8, j + .6, P(36)), 'teal_l')
    return lamp(c, i + .1, j + .16, P(44), arm=True)
def stool(c, i, j):
    x, y = c.S(i + .5, j + .5)
    c.line((x - P(6), y), (x, y - P(20)), 'slate'); c.line((x + P(6), y), (x, y - P(20)), 'charcoal')
    c.ell(x, y - P(20), P(8), P(3), 'terracotta')
def model(c, i, j):
    c.box(i + .1, j + .1, .8, .8, 0, P(22), 'walnut_l', 'walnut')
    c.box(i + .2, j + .3, .6, .4, P(22), P(6), 'linen', 'cream', 'plaster')
    c.box(i + .36, j + .36, .28, .2, P(28), P(34), 'linen', lambda a, z: 'sky_d' if z % 3 == 1 else 'cream', lambda a, z: 'sky_d' if z % 3 == 1 else 'plaster')
def coatrack(c, i, j):
    x, y = c.S(i + .5, j + .5)
    c.line((x - P(7), y + 1), (x, y - P(6)), 'walnut'); c.line((x + P(7), y + 1), (x, y - P(6)), 'walnut')
    c.rect(x, y - P(62), 1, P(62), 'walnut')
    c.rect(x - P(8), y - P(54), P(8), P(26), 'charcoal')
    c.rect(x - P(4), y - P(68), P(9), P(6), 'tobacco'); c.rect(x - P(7), y - P(63), P(14), 1, 'tobacco')
def floorlamp(c, i, j):
    x, y = c.S(i + .5, j + .5)
    c.ell(x, y, P(7), P(3), 'brass'); c.rect(x, y - P(66), 1, P(66), 'brass')
    return lamp_shade(c, x, y - P(66), P(14), P(12))
def lamp_shade(c, x, y, w, hh):
    x, y = int(x), int(y); w = max(4, w); hh = max(3, hh)
    pts = [(x - w // 2 + w // 4, y - hh), (x + w // 2 - w // 4, y - hh), (x + w // 2, y), (x - w // 2, y)]
    c.poly(pts, 'mustard'); c.line(pts[1], pts[2], 'mustard_d')
    if NIGHT: c.ed.polygon(pts, fill=150); c.ed.line((x - w // 2, y, x + w // 2, y), fill=255)
    return (x, y + 1)
def lamp(c, i, j, z, arm=False):
    x, y = c.S(i, j, z)
    if arm: c.line((x, y), (x + P(6), y - P(14))); c.line((x + P(6), y - P(14)), (x + P(12), y - P(6)), 'brass'); return lamp_shade(c, x + P(12), y - P(4), P(8), P(6))
    c.line((x, y), (x + 1, y - P(10)), 'brass')
    return lamp_shade(c, x, y - P(9), P(10), P(6))
Canvas.line_ = Canvas.line
def _line(s, a, b, c='brass'): s.d.line((a, b), c4(c), 1)
Canvas.line = _line

# --- the office ------------------------------------------------------------------
W, H = 8, 6
ITEMS = [
    (0, 0, cabinet, ()), (1, 0, planchest, ()), (2, 0, drafting, ()), (3, 1, stool, ()),
    (4, 0, radiator, ()), (5, 0, radiator, ()), (6, 0, radiator, ()), (7, 0, plant, ()),
    (0, 1, bookcase, ()), (0, 2, bookcase, ()), (0, 3, coatrack, ()), (0, 5, plant, ()),
    (4, 1, swivel, ()), (4, 2, desk, ()), (7, 2, model, ()), (7, 3, floorlamp, ()),
    (5, 4, lounge, ('mustard',)), (6, 4, tulip, ()), (7, 4, lounge, ('terracotta',)),
]
PEOPLE = [(2.5, 1.3, 'nick'), (1.4, 4.4, 'dee')]
def office(evening=False):
    global NIGHT; NIGHT = evening
    pad = 10
    w = int((W + H) * TW) + 2 * pad; hgt = int((W + H) * TH) + WALL + 2 * pad + 6
    c = Canvas(w, hgt, int(H * TW) + pad, WALL + pad)
    T = .18
    c.faceY(0, W, H, -max(3, P(8)), 0, lambda a, b: 'walnut', 1.0); c.faceX(0, H, W, -max(3, P(8)), 0, lambda a, b: 'tobacco', 1.0)
    sunlit = lambda x, y: (not NIGHT) and y < 3.4 and .14 < fr(x - y * .45) < .86 and 0 < x - y * .45 < W
    c.floor(0, 0, W, H, parquet, ao=True, sun=sunlit)
    c.floor(2, 2, 6, 4, rug(2, 2, 6, 4), sun=sunlit)
    c.faceY(0, W, 0, 0, WALL, window, .96)
    c.faceX(0, H, 0, 0, WALL, wall_left, .9)
    c.faceX(-T, 0, W, 0, WALL, lambda a, z: 'plaster_d', .7); c.faceY(-T, 0, H, 0, WALL, lambda a, z: 'plaster_d', .8)
    c.poly([c.S(-T, -T, WALL), c.S(W, -T, WALL), c.S(W, 0, WALL), c.S(0, 0, WALL), c.S(0, H, WALL), c.S(-T, H, WALL)], 'walnut_l')
    lights = []
    seq = [(i + j + .5, 0, it) for it in ITEMS for i, j in [it[:2]]] + [(p[0] + p[1], 1, p) for p in PEOPLE]
    for _, kind, it in sorted(seq, key=lambda q: (q[0], q[1])):
        if kind == 0:
            i, j, fn, a = it
            small = fn in (stool, coatrack, floorlamp, plant, tulip)
            shd = None if fn is radiator else (i + .3, j + .3, .4, .4) if small else (i + .1, j + .1, .8, .8)
            r = c.obj(fn, i, j, *a, shadow=shd)
            if fn is floorlamp: lights.append((r, 150 * K, (1.0, .78, .42), 1.0))
            if fn is drafting: lights.append((r, 80 * K, (1.0, .82, .5), .7))
            if fn is desk: lights.append((c.S(i + .2, j + .3, P(32)), 125 * K, (1.0, .82, .5), .95))
        else:
            x, y, who = it
            c.obj(lambda L: person(L, *L.S(x, y), LOOK[who]), shadow=(x - .18, y - .18, .36, .36))
    return light(c, lights)

def light(c, lights):
    base = np.array(c.im.convert('RGB')).astype(float)
    A = np.array(c.im.split()[3]) > 0
    hh, w = base.shape[:2]
    Y, X = np.mgrid[0:hh, 0:w]
    bay = np.array(BAYER)[Y % 4, X % 4] / 16
    if not NIGHT:
        sun = np.array(c.sun).astype(float) / 255 * (np.array(c.cover) == 0)
        rgb = base * (.96 + np.floor(sun * 2 + bay)[..., None] / 2 * np.array([.18, .13, .05]))
        sky = np.all(base == np.array(C['sky']), -1)
        bloom = np.array(Image.fromarray((sky * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(6 * K))).astype(float) / 255
        rgb = rgb + (np.floor(bloom * 4 + bay) / 4)[..., None] * np.array([40, 38, 30])
    else:
        L = np.zeros_like(base) + np.array([.30, .31, .46])
        for (sx, sy), rad, colr, st in lights:
            d = np.sqrt((X - sx) ** 2 + ((Y - sy) * 1.7) ** 2) / rad
            f = np.floor(np.clip(1 - d, 0, 1) ** 1.5 * st * 6 + bay) / 6
            L += f[..., None] * np.array(colr)
        rgb = base * L
        emit = np.maximum(np.array(c.emit).astype(float) / 255, np.all(base == np.array(LIT), -1) * .8)
        rgb[emit > 0] = np.maximum(rgb[emit > 0], base[emit > 0] * 1.08)
        e = Image.fromarray((emit * 255).astype(np.uint8))
        b1 = np.array(e.filter(ImageFilter.GaussianBlur(max(1, 3 * K)))).astype(float) / 255
        b2 = np.array(e.filter(ImageFilter.GaussianBlur(10 * K))).astype(float) / 255
        glow = np.floor(np.clip(b1 * .9 + b2 * 1.6, 0, 1) * 5 + bay) / 5
        rgb = rgb + glow[..., None] * np.array([150, 105, 45])
    rgb = np.clip(rgb, 0, 255).astype(np.uint8)
    out = Image.new('RGB', (w, hh), col('cream')); out.paste(Image.fromarray(rgb), mask=Image.fromarray((A * 255).astype(np.uint8)))
    return out

# --- output ----------------------------------------------------------------------
FONT = ImageFont.load_default()
def label(img, x, y, t, c='tobacco'): ImageDraw.Draw(img).text((x, y), t, fill=col(c), font=FONT)
def lineup(scale):
    """Furniture on single cells, then the cast, at native size."""
    pieces = [cabinet, planchest, drafting, stool, bookcase, desk, swivel, lounge, tulip, plant, model, coatrack, floorlamp]
    cw = int(2 * TW) + 6
    c = Canvas(cw * len(pieces), WALL + int(2 * TH) + 8, 0, WALL + 2)
    for n, fn in enumerate(pieces):
        c.ox = n * cw + cw // 2
        c.floor(0, 0, 1, 1, lambda x, y: 'plaster_d' if min(x, y, 1 - x, 1 - y) < PX() * 2 else 'plaster')
        c.obj(fn, 0, 0, shadow=(.1, .1, .8, .8))
    p = Canvas(len(LOOK) * (cw // 2 + 4), round(44 * K) + 14, 0, 0)
    for n, L in enumerate(LOOK.values()): person(p, n * (cw // 2 + 4) + cw // 4 + 2, round(44 * K) + 11, L)
    outline(p.im)
    out = Image.new('RGB', (max(c.w, p.w), c.h + p.h + 4), col('cream'))
    out.paste(c.im, (0, 0), c.im); out.paste(p.im, (0, c.h + 4), p.im)
    return out

if __name__ == '__main__':
    shots = []
    for cell, zoom in ((56, 3),):
        set_scale(cell)
        day, eve, lu = office(False), office(True), lineup(cell)
        for im, name in ((day, 'day'), (eve, 'evening'), (lu, 'kit')):
            im.save(OUT / f'office{cell}-{name}.png')
            im.resize((im.width * zoom, im.height * zoom), Image.NEAREST).save(OUT / f'office{cell}-{name}@{zoom}x.png')
        shots.append((cell, zoom, day, eve, lu))
    raise SystemExit
    rows = []
    for cell, zoom, day, eve, lu in shots:
        z = 2 if cell == 40 else 2.5
        r = [im.resize((int(im.width * z), int(im.height * z)), Image.NEAREST) for im in (day, eve)]
        k = lu.resize((int(lu.width * z), int(lu.height * z)), Image.NEAREST)
        rows.append((cell, r, k))
    Wd = max(r[0].width + r[1].width + 30 for _, r, _ in rows)
    Ht = sum(r[0].height + k.height + 60 for _, r, k in rows)
    sheet = Image.new('RGB', (Wd + 40, Ht + 30), col('cream')); y = 10
    for cell, r, k in rows:
        label(sheet, 20, y, f'CELL {cell}x{cell // 2}: walls {3 * cell // 2} px, people {round(44 * cell / 64)} px  (shown at {2 if cell == 40 else 2.5}x)', 'terracotta_d'); y += 18
        sheet.paste(r[0], (20, y)); sheet.paste(r[1], (40 + r[0].width, y)); y += r[0].height + 8
        sheet.paste(k, (20, y)); y += k.height + 30
    sheet.save(OUT / 'concept.png')
