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
            # dark inner edges, as the reference art draws them, with a light line just inside the top
            s.edge(s.S(x, y + d, z + hh), s.S(x + w, y + d, z + hh), .32)
            s.edge(s.S(x + w, y + d, z + hh), s.S(x + w, y, z + hh), .32)
            s.edge(s.S(x + w, y + d, z + hh - 1), s.S(x + w, y + d, z), .34)
            if w > .3 and d > .3: s.edge(s.S(x + .06, y + d - .06, z + hh), s.S(x + w - .06, y + d - .06, z + hh), 1.15)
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
    def obj(s, fn, *a, shadow=None, drop=0, edge=True):
        s.oy += drop  # drop: draw on a lower floor, this many px down
        if shadow: s.shadow(*shadow)
        L = Canvas(s.w, s.h, s.ox, s.oy, s)
        r = fn(L, *a)
        s.oy -= drop
        if edge: outline(L.im)
        s.im.alpha_composite(L.im); s.cover.paste(255, mask=L.im.split()[3])
        return r

def outline(im, ink=False):
    a = np.array(im); A = a[..., 3] > 0; out = a.copy()
    for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        src = np.roll(np.roll(a, dy, 0), dx, 1); sA = src[..., 3] > 0
        m = (~A) & sA & (out[..., 3] == 0)
        out[m, :3] = np.array(C['ink']) if ink else (src[m, :3] * .22 + np.array(C['ink']) * .5).astype(np.uint8); out[m, 3] = 255
    im.paste(Image.fromarray(out))

# --- floors: tiles cover 2x2 cells, few pixels of texture ---------------------------
def seam(v, n=1.0): return fr(v) < n * PX() * .5
def parquet(x, y):  # basketweave, four strips per 2x2 square
    tx, ty = math.floor(x / 2), math.floor(y / 2); u, v = fr(x / 2), fr(y / 2)
    if seam(x / 2) or seam(y / 2, 2): return 'teak'
    a = u if (tx + ty) % 2 else v
    if fr(a * 4) < PX() * 4: return 'teak_l'
    return 'oak' if math.floor(a * 4) % 2 else 'oak_l'
def rug(x0, y0, x1, y1):
    def t(x, y):
        e = min(x - x0, x1 - x, y - y0, y1 - y)
        if e < .14: return 'mustard'
        if e < .2: return 'cream'
        u, v = fr((x - x0) / 2) * 2 - 1, fr((y - y0) / 2) * 2 - 1
        r = abs(u) + abs(v)
        if r < .22: return 'mustard'
        if .5 < r < .62: return 'rose'
        px, py = scr(x, y)
        return 'terracotta' if (px + py) % 2 else sh('terracotta', .9)
    return t
def scr(x, y): return round((x - y) * TW), round((x + y) * TH)
def dotgrid(base, dot):
    """Single-pixel dots on a fixed 2:1 lattice: every 16 px along a row, rows 8 px apart,
    and a small diamond of four dots in the middle of every 32x16 repeat."""
    def t(x, y):
        px, py = scr(x, y)
        if px % 16 == 0 and py % 8 == 0: return dot
        cx, cy = (px - 16) % 32, (py - 8) % 16
        if (cx, cy) in ((4, 0), (28, 0), (0, 2), (0, 14)): return dot
        return base
    return t
def checker(a, b):
    def t(x, y):
        px, py = scr(x, y); return a if (px + py) % 2 else b
    return t
def lino(base, fl):
    def t(x, y):
        if seam(x / 2) or seam(y / 2, 2): return sh(base, .88)
        r = h(math.floor(x * 2 * TW), math.floor(y * 2 * TW))
        return fl[int(r * 997) % len(fl)] if r < .006 else base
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
    return person_h(s, cx, fy, L)
def person_h(s, cx, fy, L):
    """Chunky three-quarter figure, facing down and to the left. Each part (legs, back arm,
    torso, front arm, head) is drawn on its own layer and outlined in black, so the lines
    run between the parts as well as round the outside. Flat colour, one shade per part."""
    Hh = round(46 * K)
    u = lambda f: max(1, round(Hh * f))
    skin, hair, suit = col(L['skin']), col(L['hair']), col(L['suit'])
    sd, kd = sh(suit, .72), sh(skin, .82)
    shoe, leg, tor, hd, hr = u(.05), u(.27), u(.33), u(.26), u(.08)
    bw, hw = u(.28), u(.25); bw += bw % 2
    x0 = cx - bw // 2; hx = cx - hw // 2 - u(.03)
    yl = fy - shoe - leg; yt = yl - tor; yh = yt - hd + 1
    def part(draw):
        p = Canvas(s.w, s.h, s.ox, s.oy, s.main); draw(p.rect, p.put); outline(p.im, ink=True); s.im.alpha_composite(p.im)
    def legs(R, Pt):
        if 'skirt' in L:
            sk = col(L['skirt']); ks = leg * 6 // 10
            R(x0 + 1, yl + ks, bw // 2 - 2, leg - ks, skin); R(x0 + bw // 2 + 1, yl + ks, bw // 2 - 2, leg - ks, kd)
            R(x0, yl, bw, ks, sk); R(x0 + bw * 2 // 3, yl, bw - bw * 2 // 3, ks, sh(sk, .78))
        else:
            tr = col(L.get('trousers', L['suit']))
            R(x0, yl, bw // 2 - 1, leg + 1, tr); R(x0 + bw // 2, yl, bw - bw // 2, leg, sh(tr, .76))
        R(x0 - u(.05), fy - shoe + 1, bw // 2 + u(.04), shoe, 'ink'); R(x0 + bw // 2 - u(.03), fy - shoe, bw // 2 + u(.02), shoe, 'ink')
        R(x0 - u(.05), fy - shoe + 1, u(.06), 1, 'charcoal')
    def back_arm(R, Pt):
        R(x0 + bw - 1, yt + 2, u(.07), tor - u(.08), sd); R(x0 + bw - 1, yt + tor - u(.06), u(.07), u(.05), kd)
    def torso(R, Pt):
        R(x0, yt, bw, tor, suit); R(x0 + bw * 2 // 3, yt, bw - bw * 2 // 3, tor, sd)
        R(x0, yl - 2, bw, 2, sh(suit, .8))
        m = x0 + bw // 2 - 2
        if L.get('turtle'): R(m, yt, u(.08), tor - 2, col(L['turtle']))
        elif 'tie' in L:
            R(m - 1, yt, u(.1), u(.1), 'linen'); R(m, yt + 1, max(1, u(.04)), tor * 2 // 3, col(L['tie']))
            Pt(m - 2, yt + u(.12), sh(suit, .7))
        elif 'skirt' in L: R(m, yt, u(.08), u(.05), 'linen')
        elif L.get('style') == 'cap':
            for k in range(3): Pt(m, yt + 3 + k * u(.08), 'brass'); Pt(m + u(.08), yt + 3 + k * u(.08), 'brass')
        else: R(m, yt, u(.08), u(.06), sh(suit, 1.15))
    def front_arm(R, Pt):
        aw = u(.08)
        R(x0 - aw + 1, yt + 2, aw, tor - u(.07), sh(suit, 1.06)); R(x0 - aw + 2, yt + 2, aw - 1, tor - u(.07), suit) if aw > 2 else None
        R(x0 - aw + 1, yt + tor - u(.05), aw, u(.06), skin)
    def head(R, Pt):
        R(hx, yh, hw, hd, skin); R(hx + hw - u(.07), yh + 1, u(.07), hd - 1, kd)
        Pt(hx, yh + hd - 1, None); R(hx - 1, yh + hd // 2, 1, u(.05), skin)            # nose, facing left
        R(hx + hw, yh + hd // 3, 1, u(.07), kd)                                        # ear
        ey = yh + hd // 2 - 1; eh = 2 if Hh >= 36 else 1
        R(hx + 1, ey, 1, eh, 'ink'); R(hx + hw // 2, ey, 1, eh, 'ink')
        if L.get('glasses'): R(hx, ey - 1, hw // 2 + 2, 1, 'ink')
        R(hx + 1, yh + hd - u(.06), u(.06), 1, sh(skin, .66))                          # mouth
        st = L['style']; hd2 = sh(hair, .76); top = yh - hr
        if st == 'bald':
            R(hx + hw - u(.1), yh + 1, u(.1), hd // 2, hair); R(hx + 1, yh, hw - 2, 1, sh(skin, 1.06))
        elif st == 'cap':
            R(hx - 1, top - 1, hw + 2, hr + 2, suit); R(hx + hw // 2, top - 1, hw - hw // 2 + 1, hr + 2, sd)
            R(hx - 1, yh + 1, hw + 2, 1, 'brass'); R(hx - u(.06), yh + 2, hw // 2 + u(.06), 1, 'ink')
        else:
            R(hx - 1, top, hw + 2, hr + 2, hair); R(hx + hw // 2 + 1, top, hw - hw // 2, hr + 2, hd2)
            R(hx + hw - u(.09), yh + 1, u(.1), hd // 2, hair)                           # hair at the back of the head
            R(hx + 1, top + 1, u(.08), 1, sh(hair, 1.5))                                 # a shine
            if st == 'bun': R(hx + hw - u(.08), top - u(.06), u(.1), u(.08), hair)
            if st == 'bouffant': R(hx - 1, top - u(.05), hw + 3, u(.05), hair); R(hx + hw - 1, yh, u(.07), hd * 3 // 4, hd2); R(hx - 1, yh + 1, 1, hd // 3, hair)
            if st == 'bob': R(hx + hw - u(.08), yh, u(.1), hd * 3 // 4, hd2); R(hx - 1, yh, 2, hd // 3, hair)
            if st == 'short': R(hx, yh + 1, u(.06), 1, hair)
    for f in (legs, back_arm, torso, front_arm, head): part(f)
def _person_r_call(s, cx, fy, L):
    return person_r(s, cx, fy, L)
def person_r(s, cx, fy, L):
    """Proportions measured off a 1:1 classic hotel-game banner: head (with hair) about a third,
    torso a third, legs a third; 46 px tall on a 64x32 cell, head 11 px wide, torso 13."""
    R, Pt = s.rect, s.put
    Hh = round(46 * K)
    u = lambda f: max(1, round(Hh * f))
    skin, hair, suit = col(L['skin']), col(L['hair']), col(L['suit'])
    sd, kd = sh(suit, .74), sh(skin, .84)
    shoe, leg, tor, hd, hr = u(.04), u(.30), u(.35), u(.25), u(.07)
    bw = u(.28); hw = u(.24)
    x0, hx = cx - bw // 2, cx - hw // 2
    yl = fy - shoe - leg; yt = yl - tor; yh = yt - hd
    # legs
    if 'skirt' in L:
        sk = col(L['skirt']); ks = leg * 6 // 10
        R(x0, yl, bw, ks, sk); R(x0 + bw // 2, yl, bw - bw // 2, ks, sh(sk, .78))
        R(x0 + 1, yl + ks, max(1, bw // 3), leg - ks, skin); R(x0 + bw - 1 - max(1, bw // 3), yl + ks, max(1, bw // 3), leg - ks, kd)
    else:
        tr = col(L.get('trousers', L['suit'])); g = 1 if bw >= 8 else 0
        R(x0, yl, bw // 2, leg, tr); R(x0 + bw // 2 + g, yl, bw - bw // 2 - g, leg, sh(tr, .74))
    R(x0 - (1 if bw > 9 else 0), fy - shoe, bw // 2, shoe, 'ink'); R(x0 + bw // 2 + 1, fy - shoe, bw - bw // 2, shoe, 'ink')
    # torso, a little wider at the shoulders
    R(x0, yt, bw, tor, suit); R(x0 + bw // 2 + 1, yt, bw - bw // 2 - 1, tor, sd); R(x0, yt, 1, tor, sh(suit, 1.12))
    R(x0, yl - 1, bw, 1, sh(suit, .6))
    mid = cx - 1
    if L.get('turtle'): R(mid, yt, 2, tor - 1, col(L['turtle']))
    elif 'tie' in L:
        R(mid - (1 if bw > 10 else 0), yt, 2 + (2 if bw > 10 else 0), max(2, tor // 3), 'linen'); R(mid, yt + 1, max(1, bw // 8), max(2, tor * 2 // 3), col(L['tie']))
    elif 'skirt' in L: R(mid, yt, 2, max(1, tor // 6), 'linen')
    elif L.get('style') == 'cap':
        for k in range(3): Pt(cx - 2, yt + 2 + k * max(2, tor // 4), 'brass'); Pt(cx + 1, yt + 2 + k * max(2, tor // 4), 'brass')
    # arms hang the length of the torso, hands at the hips
    aw = 2 if Hh >= 40 else 1; ah = tor - max(1, tor // 6)
    R(x0 - aw, yt + 1, aw, ah, sh(suit, 1.04)); R(x0 + bw, yt + 1, aw, ah, sh(suit, .62))
    R(x0 - aw, yt + 1 + ah, aw, max(1, aw), skin); R(x0 + bw, yt + 1 + ah, aw, max(1, aw), kd)
    # neck and head
    R(cx - 1, yt - 1, 2, 1, kd)
    R(hx, yh, hw, hd - 1, skin); R(hx + hw - max(1, hw // 4), yh + 1, max(1, hw // 4), hd - 2, kd)
    if hw >= 9: R(hx - 1, yh + hd // 3, 1, hd // 3, skin)
    ey = yh + hd // 2; eh = 2 if Hh >= 40 else 1
    if L.get('glasses'):
        R(hx + 1, ey - 1, hw - 2, 1, 'ink'); R(hx + 1, ey, 1, eh, 'ink'); R(hx + hw // 2 + 1, ey, 1, eh, 'ink'); R(hx + hw - 2, ey, 1, eh, 'ink')
    R(hx + max(1, hw // 4), ey, 1, eh, 'ink'); R(hx + hw - 1 - max(2, hw // 3), ey, 1, eh, 'ink')
    if Hh >= 40: R(hx + hw // 2 - 1, ey + 3, 2, 1, sh(skin, .7))
    # hair
    st = L['style']; hd2 = sh(hair, .78); top = yh - hr
    if st == 'bald':
        R(hx, yh + 1, 1, hd // 2, hair); R(hx + hw - 1, yh + 1, 1, hd // 2, hd2)
    elif st == 'cap':
        R(hx - 1, top - 1, hw + 2, hr + 2, suit); R(hx + hw // 2, top - 1, hw - hw // 2 + 1, hr + 2, sd); R(hx - 1, yh + 1, hw + 2, 1, 'brass'); R(hx - 2, yh + 2, hw // 2 + 2, 1, 'ink')
    else:
        R(hx - 1, top, hw + 2, hr + 1, hair); R(hx + hw // 2 + 1, top, hw - hw // 2, hr + 1, hd2)
        if st == 'bun': R(cx - 2, top - u(.06), 4, u(.06), hair)
        if st == 'bouffant': R(hx - 1, top - u(.05), hw + 2, u(.05), hair); R(hx - 2, yh, 2, hd * 2 // 3, hair); R(hx + hw, yh, 2, hd * 2 // 3, hd2)
        if st == 'bob': R(hx - 1, yh, 2, hd * 2 // 3, hair); R(hx + hw - 1, yh, 2, hd * 2 // 3, hd2)
        if st == 'short': R(hx, yh + 1, 1, max(1, hd // 4), hair)
def _person_old(s, cx, fy, L):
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
    bw = max(5, round(Hh * .3)) | 0; bw += bw % 2  # even body width
    hw = bw                                      # head width
    leg = round(Hh * .3); tor = round(Hh * .3); hd = max(4, round(Hh * .3))  # big head, as in the 56 px figures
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
            c.obj(lambda L: person(L, *L.S(x, y), LOOK[who]), shadow=(x - .18, y - .18, .36, .36), edge=False)
    return light(c, lights)

def light(c, lights, bg='cream'):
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
        L = np.zeros_like(base) + np.array([.42, .38, .46])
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
    out = Image.new('RGB', (w, hh), col(bg)); out.paste(Image.fromarray(rgb), mask=Image.fromarray((A * 255).astype(np.uint8)))
    return out

# --- floor 21: reception, the drafting room and a sunken lounge ------------------------
VOID = '0f0d0c'
def tiles(x, y):  # warm reception tile, 2x2 cells, dark grout
    if seam(x / 2, 1.5) or seam(y / 2, 3): return 'walnut_l'
    return 'oak' if (math.floor(x / 2) + math.floor(y / 2)) % 2 else 'teak_l'
def counter(c, i, j, prop=None):
    hgt = P(22)
    c.box(i, j + .2, 1, .6, 0, hgt, 'walnut', lambda a, z: 'tobacco' if seam(a * 3, 1.5) or z < 2 else 'walnut', 'tobacco')
    c.box(i, j + .14, 1, .72, hgt, max(2, P(4)), 'teak_l', 'teak', 'walnut')
    z = hgt + max(2, P(4)); x, y = c.S(i + .5, j + .45, z)
    if prop == 'phone': c.rect(x - P(5), y - P(5), P(10), P(5), 'ink'); c.rect(x - P(6), y - P(7), P(12), P(2), 'charcoal')
    elif prop == 'bell': c.ell(x, y - P(2), P(3), P(3), 'brass'); c.put(x, y - P(5), 'brass')
    elif prop == 'flowers':
        c.rect(x - P(3), y - P(10), P(6), P(10), 'teal')
        for k in range(6): c.ell(x - P(6) + int(h(k, 3) * P(12)), y - P(12) - int(h(k, 4) * P(12)), P(2), P(2), 'linen' if k % 2 else 'leaf')
    elif prop == 'book': c.floor(i + .3, j + .3, i + .7, j + .6, lambda a, b: 'linen' if (b - j) > .45 else 'terracotta_d', z)
def sidelamp(c, i, j):
    c.box(i + .25, j + .25, .5, .5, 0, P(18), 'walnut_l', 'walnut', 'tobacco')
    x, y = c.S(i + .5, j + .5, P(18))
    c.ell(x, y - P(2), P(5), P(3), 'brass'); c.rect(x - P(2), y - P(14), P(4), P(12), 'brass')
    return lamp_shade(c, x, y - P(14), P(18), P(12))
def rail(c, i, j):
    for px_ in (i + .06, i + .94): c.box(px_ - .04, j + .86, .08, .08, 0, P(22), 'brass')
    c.box(i, j + .85, 1, .1, P(22), max(2, P(3)), 'brass', 'mustard_d', 'mustard_d')
    for k in range(1, 4): c.box(i + k * .25 - .02, j + .88, .04, .04, 0, P(22), 'mustard_d')
def sconce(c, y, z):
    x, yy = c.S(.02, y, z)
    c.rect(x - 1, yy - P(2), 3, P(8), 'brass')
    return lamp_shade(c, x + 1, yy - P(4), P(12), P(9))

AW, AH, BW, BH = 12, 7, 6, 3  # room A is 12x7; the lounge is 6x3 in front of its left half, one step down
def back_wall(t, z):
    if t >= 6: return window(t, z)
    if 1.85 < t < 5.15 and WALL * .55 < z < WALL * .7:  # the firm's name, brass on walnut
        if z < WALL * .56 + 1 or z > WALL * .69 - 1 or t < 1.9 or t > 5.1: return 'walnut'
        return 'brass' if (fr(t * 3.2) < .7 and fr(t * 16) < .55 and abs(z - WALL * .625) < WALL * .03) else 'walnut'
    if abs(t - .9) < .25 and WALL * .45 < z < WALL * .78: return frame(t - .9, z, .25)
    return plaster(t, z)
def frame(dt, z, half):
    if abs(dt) > half - .03 or z < WALL * .47 or z > WALL * .76: return 'walnut'
    return 'teal_l' if abs(z - WALL * .58) < 1 or abs(dt) < .015 else 'linen'
def left_wall(t, z):
    if 1.1 < t < 1.9 and z < WALL * .74:  # the lift: brass frame, steel doors
        if t < 1.16 or t > 1.84 or z > WALL * .7: return 'brass'
        if abs(t - 1.5) < .012: return 'ink'
        return 'steel_l' if fr(t * 6) > .1 else 'steel'
    if abs(t - 1.5) < .14 and WALL * .76 < z < WALL * .86: return 'brass' if abs(t - 1.5) > .1 or z < WALL * .78 else 'linen'  # floor dial
    if 2.55 < t < 3.45 and WALL * .4 < z < WALL * .78:  # directory board
        if t < 2.6 or t > 3.4 or z < WALL * .42 or z > WALL * .76: return 'walnut'
        return 'linen' if (z % 5 == 0 and .2 < fr(t * 1.2) < .8) else 'tobacco'
    if 4.15 < t < 4.85 and z < WALL * .76: return wall_left(t, z)  # the door through to the offices
    if abs(t - 6) < .25 and WALL * .45 < z < WALL * .78: return frame(t - 6, z, .25)
    return plaster(t, z)
def lounge_wall(t, z):
    if abs(t - 8.5) < .3 and WALL * .4 < z < WALL * .8: return frame(t - 8.5, z, .3)
    return plaster(t, z)

def floor21(evening=False):
    global NIGHT; NIGHT = evening
    pad, T = 14, .22
    step, slab = P(10), P(12)
    w = int((AW + AH + BH) * TW) + 2 * pad; hgt = int((AW + AH) * TH) + WALL + 2 * pad + slab + step + 20
    c = Canvas(w, hgt, int((AH + BH) * TW) + pad, WALL + pad + 6)
    # slab edges in cream, like a model cut from card
    c.faceY(BW, AW, AH, -slab, 0, lambda a, z: 'cream' if z > 1 else 'plaster_d', .95)
    c.faceX(0, AH, AW, -slab, 0, lambda a, z: 'cream' if z > 1 else 'plaster_d', .8)
    c.faceY(0, BW, AH + BH, -slab - step, -step, lambda a, z: 'cream' if z > 1 else 'plaster_d', .95)
    c.faceX(AH, AH + BH, BW, -slab - step, -step, lambda a, z: 'cream' if z > 1 else 'plaster_d', .8)
    # walls first, floors over their feet
    c.faceY(0, AW, 0, 0, WALL, back_wall, .96)
    c.faceX(0, AH, 0, 0, WALL, left_wall, .88)
    c.faceX(AH, AH + BH, 0, -step, WALL, lambda t, z: lounge_wall(t + AH, z - step) if z >= step else 'walnut', .88)
    sunlit = lambda x, y: (not NIGHT) and x > 6 and y < 3 and .14 < fr(x - y * .45) < .86
    c.floor(0, 0, 6, AH, tiles, ao=True)
    c.floor(6, 0, AW, AH, dotgrid('plaster', 'plaster_d'), ao=True, sun=sunlit)
    c.floor(0, AH, BW, AH + BH, parquet, z=-step, ao=True)
    c.floor(.6, AH + .5, 5.4, AH + 2.6, rug(.6, AH + .5, 5.4, AH + 2.6), z=-step)
    c.faceY(0, BW, AH, -step, 0, lambda a, z: 'teak' if z < step - 2 else 'teak_l', .9)  # the step down
    # wall ends and caps, with dark edges
    c.faceX(-T, 0, AW, 0, WALL, lambda a, z: 'cream', .72); c.faceY(-T, 0, AH + BH, -step, WALL, lambda a, z: 'cream', .86)
    cap = [c.S(-T, -T, WALL), c.S(AW, -T, WALL), c.S(AW, 0, WALL), c.S(0, 0, WALL), c.S(0, AH + BH, WALL), c.S(-T, AH + BH, WALL)]
    c.poly(cap, 'cream')
    for a, b in zip(cap, cap[1:] + cap[:1]): c.d.line((a, b), c4(sh('walnut', .8)), 1)
    lights = []
    A = [  # room A, on the floor
        (0, 0, plant, ()), (5, 0, plant, ()),
        (2, 3, counter, ('book',)), (3, 3, counter, ('phone',)), (4, 3, counter, ('bell',)), (5, 3, counter, ('flowers',)),
        (2, 1, cabinet, ()),
        (7, 0, drafting, ()), (9, 0, drafting, ()), (11, 0, planchest, ()), (11, 1, cabinet, ()), (11, 2, bookcase_r, ()),
        (7, 2, stool, ()), (9, 2, stool, ()),
        (10, 5, model, ()), (8, 6, floorlamp, ()), (11, 4, plant, ()),
        (0, 4, coatrack, ()),
        (0, 6, rail, ()), (1, 6, rail, ()), (2, 6, rail, ()), (3, 6, rail, ()),
    ]
    B = [  # the lounge, one step down
        (0, AH, sidelamp, ()), (1, AH, lounge, ('mustard',)), (2, AH, tulip, ()), (3, AH, lounge, ('terracotta',)), (4, AH, sidelamp, ()),
        (5, AH + 2, plant, ()), (0, AH + 2, plant, ()),
    ]
    P_A = [(3.5, 2.35, 'margaret'), (0.55, 1.6, 'lou'), (7.5, 1.6, 'ruth'), (9.6, 1.7, 'frank'), (6.4, 4.4, 'hensley'), (7.2, 4.9, 'teddy'),
           (5.2, 5.6, 'nick'), (10.6, 4.5, 'arthur'), (3.0, 4.6, 'dee')]
    P_B = [(2.6, AH + 2.0, 'pruitt')]
    seq = [(i + j + .5, 0, (i, j, fn, a, 0)) for i, j, fn, a in A] + [(i + j + .5, 0, (i, j, fn, a, step)) for i, j, fn, a in B]
    seq += [(x + y, 1, (x, y, who, 0)) for x, y, who in P_A] + [(x + y, 1, (x, y, who, step)) for x, y, who in P_B]
    for _, kind, it in sorted(seq, key=lambda q: (q[0], q[1])):
        if kind == 0:
            i, j, fn, a, dr = it
            small = fn in (stool, coatrack, floorlamp, plant, tulip, sidelamp)
            shd = None if fn is rail else (i + .3, j + .3, .4, .4) if small else (i + .08, j + .08, .84, .84)
            r = c.obj(fn, i, j, *a, shadow=shd, drop=dr)
            if fn in (floorlamp, sidelamp): lights.append(((r[0], r[1] + dr), 130 * K, (1.0, .78, .42), 1.0))
            if fn is drafting: lights.append((r, 70 * K, (1.0, .82, .5), .7))
        else:
            x, y, who, dr = it
            c.obj(lambda L: person(L, *L.S(x, y), LOOK[who]), shadow=(x - .18, y - .18, .36, .36), drop=dr, edge=False)
    for y in (AH + .6, AH + 2.4):
        r = c.obj(sconce, y, WALL * .62 - step); lights.append((r, 90 * K, (1.0, .8, .45), .8))
    r = c.obj(sconce, 4.0, WALL * .62); lights.append((r, 80 * K, (1.0, .8, .45), .7))
    lights.append((c.S(4, 3.5, P(40)), 160 * K, (1.0, .85, .55), .55))  # the reception desk under a ceiling light
    return light(c, lights, VOID)
def bookcase_r(c, i, j):  # a bookcase against the back wall, facing the room
    hgt = P(64); sh_ = hgt // 3
    def shelves(a, z):
        u = a / .9
        if u < .06 or u > .94 or z % sh_ == 0 or z >= hgt - 1: return 'walnut'
        k = math.floor(u * 9 + (z // sh_) * 2.3)
        if z % sh_ > sh_ * (.6 + .3 * h(k, z // sh_)): return 'tobacco'
        return ['terracotta', 'olive', 'navy', 'mustard_d', 'teal', 'linen'][int(h(k, z // sh_, 3) * 6)]
    c.box(i + .05, j + .04, .9, .36, 0, hgt, 'walnut_l', shelves, 'walnut')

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
    p = Canvas(len(LOOK) * (cw // 2 + 4), round(46 * K) + 16, 0, 0)
    for n, L in enumerate(LOOK.values()): person(p, n * (cw // 2 + 4) + cw // 4 + 2, round(46 * K) + 12, L)
    out = Image.new('RGB', (max(c.w, p.w), c.h + p.h + 4), col('cream'))
    out.paste(c.im, (0, 0), c.im); out.paste(p.im, (0, c.h + 4), p.im)
    return out

if __name__ == '__main__':
    for cell in (64, 40):
        set_scale(cell)
        for ev, n in ((False, 'day'), (True, 'evening')):
            im = floor21(ev); im.save(OUT / f'floor21-{cell}-{n}.png')
        lineup(cell).save(OUT / f'kit{cell}.png')
