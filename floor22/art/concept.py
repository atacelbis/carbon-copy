"""FLOOR 22 | Art concept sheet. Civilian mid-century pixel art.

One module is a 64x32 diamond (twice the current placeholder map), walls are
88 px high and people are about 44 px tall. Everything is drawn from a small
warm palette with no anti-aliasing. Run: python3 art/concept.py
"""
from PIL import Image, ImageDraw, ImageFont
from pathlib import Path
import math

OUT = Path(__file__).parent
TW, TH, WALL = 32, 16, 88

# --- palette ----------------------------------------------------------------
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
def col(c): return C[c] if isinstance(c, str) else c
def sh(c, f):
    c = col(c); return tuple(max(0, min(255, int(v * f))) for v in c[:3])
def h(*a):  # stable hash in [0,1)
    n = 0
    for v in a: n = (n * 73856093) ^ int(v * 1000003) & 0xffffffff
    n = (n ^ (n >> 13)) * 1274126177 & 0xffffffff
    return (n ^ (n >> 16)) / 2**32
fr = lambda v: v - math.floor(v)

# --- a tiny renderer ----------------------------------------------------------
class Scene:
    def __init__(s, w, hgt, ox, oy, bg='cream'):
        s.im = Image.new('RGB', (w, hgt), col(bg)); s.px = s.im.load(); s.d = ImageDraw.Draw(s.im)
        s.ox, s.oy, s.w, s.h = ox, oy, w, hgt
    def S(s, x, y, z=0): return (s.ox + (x - y) * TW, s.oy + (x + y) * TH - z)
    def put(s, x, y, c):
        if 0 <= x < s.w and 0 <= y < s.h and c is not None: s.px[x, y] = col(c)
    def floor(s, x0, y0, x1, y1, tex, z=0):
        xs = [s.S(x, y, z) for x in (x0, x1) for y in (y0, y1)]
        for sy in range(int(min(p[1] for p in xs)), int(max(p[1] for p in xs)) + 1):
            for sx in range(int(min(p[0] for p in xs)), int(max(p[0] for p in xs)) + 1):
                a = (sx + .5 - s.ox) / TW; b = (sy + .5 - s.oy + z) / TH
                x, y = (a + b) / 2, (b - a) / 2
                if x0 <= x < x1 and y0 <= y < y1: s.put(sx, sy, tex(x, y))
    def faceY(s, x0, x1, Y, z0, z1, tex):  # vertical face at y=Y, seen from the front-left
        a, b = s.S(x0, Y), s.S(x1, Y)
        for sx in range(int(a[0]), int(b[0])):
            x = (sx + .5 - s.ox) / TW + Y; base = s.oy + (x + Y) * TH
            for z in range(z0, z1): s.put(sx, int(base - z - .5), tex(x - x0, z - z0))
    def faceX(s, y0, y1, X, z0, z1, tex):  # vertical face at x=X, seen from the front-right
        a, b = s.S(X, y1), s.S(X, y0)
        for sx in range(int(a[0]), int(b[0])):
            y = X - (sx + .5 - s.ox) / TW; base = s.oy + (X + y) * TH
            for z in range(z0, z1): s.put(sx, int(base - z - .5), tex(y - y0, z - z0))
    def box(s, x, y, w, d, z, hgt, top, left, right):
        t = lambda c: c if callable(c) else (lambda *_: c)
        s.faceY(x, x + w, y + d, z, z + hgt, t(left))
        s.faceX(y, y + d, x + w, z, z + hgt, t(right))
        s.floor(x, y, x + w, y + d, t(top), z + hgt)
    def rect(s, x, y, w, hh, c): s.d.rectangle((x, y, x + w - 1, y + hh - 1), col(c))
    def ell(s, cx, cy, rx, ry, c): s.d.ellipse((cx - rx, cy - ry, cx + rx - 1, cy + ry - 1), col(c))
    def line(s, a, b, c): s.d.line((a, b), col(c))

# --- floors -------------------------------------------------------------------
def parquet(x, y):
    row = math.floor(y * 4); off = (row % 2) * .5; pl = math.floor(x * 2 + off)
    if fr(y * 4) < .1: return 'teak'
    if fr(x * 2 + off) < .03: return 'teak'
    r = h(row, pl)
    base = 'oak' if r < .45 else 'oak_l' if r < .8 else 'teak_l'
    return 'teak_l' if base == 'oak' and h(x * 40 // 1, row) < .06 else base
def rug(x0, y0, x1, y1):
    def t(x, y):
        e = min(x - x0, x1 - x, y - y0, y1 - y)
        if e < .12: return 'mustard'
        if e < .17: return 'cream'
        if e < .22: return 'terracotta_d'
        u, v = fr((x - x0) * 1.5), fr((y - y0) * 1.5)
        dd = abs(u - .5) + abs(v - .5)
        if dd < .12: return 'mustard'
        if .3 < dd < .36: return 'rose'
        return 'terracotta'
    return t
def lino(base, fl):
    def t(x, y):
        if fr(x * 2) < .025 or fr(y * 2) < .05: return sh(base, .93)
        r = h(math.floor(x * 64), math.floor(y * 64))
        return fl[int(r * 997) % len(fl)] if r < .035 else base
    return t
def terrazzo(x, y):
    if fr(x / 2) < .015 or fr(y / 2) < .03: return 'brass'
    r = h(math.floor(x * 24), math.floor(y * 24))
    if r < .18: return ['plaster_d', 'terracotta', 'teal_l', 'olive', 'cream'][int(r * 1e4) % 5]
    return 'plaster'
def checks(x, y):
    return 'cream' if (math.floor(x * 2) + math.floor(y * 2)) % 2 else 'terracotta'

# --- walls ----------------------------------------------------------------------
def wainscot(t, z, f=1):
    if z < 4: return sh('walnut', f)
    if z < 30:
        if fr(t * 2) < .04 or z in (6, 27): return sh('walnut_l', f)
        return sh('teak', f * (1 if h(math.floor(t * 64), z // 3) > .15 else .94))
    if z < 33: return sh('walnut_l', f)
    return None
def plaster(t, z, f=1):
    w = wainscot(t, z, f)
    if w: return w
    if z >= WALL - 4: return sh('plaster_d', f)
    return sh('plaster', f * (1 if h(math.floor(t * 64), z) > .04 else .97))
NIGHT = False
LIT = (242, 200, 122)  # lit windows: the evening pass leaves this colour alone
def window(t, z, f=1, open_=.55):
    w = wainscot(t, z, f)
    if w: return w
    u = fr(t)
    if z < 36 or z >= WALL - 6 or u < .05 or u > .95: return sh('walnut', f)
    top = 36 + (WALL - 42) * open_
    if z > top:  # venetian blinds, drawn half down
        return sh('linen', f) if (z % 3) else sh('plaster_d', f)
    if z > top - 2: return sh('walnut_l', f)
    sky = sh('sky', f) if z > 50 else sh('sky_d', f)
    if NIGHT: sky = 'navy'
    # the Roosevelt Hotel across the street: cream brick, rows of windows
    bh = 58 + 8 * (math.floor(t * 1.5) % 2)
    if z < bh:
        if bh - 3 <= z: return sh('plaster', f)
        if (z % 7 in (2, 3, 4)) and (.3 < fr(t * 5) < .6):
            if NIGHT: return LIT if h(math.floor(t * 5), z // 7) < .45 else 'ink'
            return sh('slate', f)
        if NIGHT: return 'charcoal'
        return sh('plaster_d', f)
    return sky
def frame_art(cx, cz, w, hh):  # an elevation drawing, framed
    def f(t, z, base):
        dx, dz = t - cx, z - cz
        if abs(dx) * 64 > w / 2 or abs(dz) > hh / 2: return base(t, z)
        if abs(dx) * 64 > w / 2 - 2 or abs(dz) > hh / 2 - 2: return 'walnut'
        lx = dx * 64
        if dz == -hh // 2 + 5: return 'teal'
        if -hh // 2 + 5 < dz < hh // 2 - 7 and abs(lx) < w / 2 - 7:
            if abs(lx) % 5 < 1 or (dz % 4 == 0): return 'teal_l'
        return 'linen'
    return f

# --- people ------------------------------------------------------------------------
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
def person(s, cx, fy, L, face=1):
    """cx,fy: the foot point. About 44 px tall, three-quarter view."""
    R = s.rect
    skin = col(tuple(bytes.fromhex(L['skin']))); hair = tuple(bytes.fromhex(L['hair'])) if len(L['hair']) == 6 and L['hair'] not in C else col(L['hair'])
    suit = col(L['suit']) if L['suit'] in C else tuple(bytes.fromhex(L['suit']))
    hx = lambda k, d: (col(L[k]) if L[k] in C else tuple(bytes.fromhex(L[k]))) if k in L else d
    dark = sh(suit, .78)
    s.ell(cx, fy, 8, 3, sh('teak', .7))  # shadow (overwritten by floor tint in evening)
    if 'skirt' in L:
        sk = hx('skirt', suit)
        R(cx - 3, fy - 8, 2, 7, sh(skin, .92)); R(cx + 1, fy - 8, 2, 7, sh(skin, .85))
        R(cx - 4, fy - 1, 3, 1, 'ink'); R(cx + 1, fy - 1, 3, 1, 'ink')
        for i in range(10): R(cx - 5 + (0 if i > 6 else 0), fy - 17 + i, 11, 1, sk if i % 9 else sh(sk, .85))
        R(cx + 3, fy - 17, 2, 10, sh(sk, .8))
        if L.get('floral'):
            for i in range(14): s.put(cx - 5 + int(h(i, 1) * 10), fy - 17 + int(h(i, 2) * 10), 'linen' if i % 2 else 'leaf')
    else:
        tr = hx('trousers', suit)
        R(cx - 4, fy - 16, 3, 14, tr); R(cx + 1, fy - 16, 3, 14, sh(tr, .8))
        R(cx - 5, fy - 2, 4, 2, 'ink'); R(cx + 1, fy - 2, 4, 2, 'ink')
    # torso
    body = suit
    R(cx - 6, fy - 31, 12, 15, body); R(cx + 3, fy - 31, 3, 15, dark)
    if L.get('turtle'):
        t = col(L['turtle']); R(cx - 2, fy - 31, 4, 13, t); R(cx - 2, fy - 33, 4, 2, t)
    elif L.get('sleeves'):
        R(cx - 6, fy - 31, 12, 15, 'linen'); R(cx + 3, fy - 31, 3, 15, 'plaster_d')
        R(cx - 1, fy - 30, 2, 9, hx('tie', 'ink')); R(cx - 6, fy - 17, 12, 1, 'walnut')
    elif L.get('blouse'):
        R(cx - 2, fy - 31, 4, 3, 'linen')
        if L.get('cardigan'): R(cx - 1, fy - 28, 2, 12, 'linen'); [s.put(cx + 1, fy - 27 + 3 * i, 'brass') for i in range(4)]
    else:
        R(cx - 2, fy - 31, 4, 9, 'linen')
        s.put(cx - 3, fy - 30, dark); s.put(cx + 2, fy - 30, dark)
        if L.get('tie'): R(cx - 1, fy - 30, 2, 8, hx('tie', 'ink'))
        R(cx - 3, fy - 23, 1, 7, dark)
        if L.get('buttons'): [s.put(cx - 4 + 7 * (i % 2), fy - 28 + 3 * (i // 2), 'brass') for i in range(6)]
    if L.get('cardigan') and L.get('floral'): R(cx - 6, fy - 31, 3, 14, 'plaster'); R(cx + 3, fy - 31, 3, 14, 'plaster_d')
    if L.get('square'): R(cx - 5, fy - 28, 2, 1, 'linen')
    if L.get('pearls'): [s.put(cx - 2 + i, fy - 31 + (1 if 0 < i < 3 else 0), 'linen') for i in range(4)]
    # arms
    arm = 'linen' if L.get('sleeves') else suit
    R(cx - 8, fy - 30, 2, 11, arm); R(cx + 6, fy - 30, 2, 11, sh(col(arm), .75))
    if L.get('sleeves'): R(cx - 8, fy - 23, 2, 4, skin); R(cx + 6, fy - 23, 2, 4, sh(skin, .85))
    R(cx - 8, fy - 19, 2, 2, skin); R(cx + 6, fy - 19, 2, 2, sh(skin, .85))
    # head
    R(cx - 1, fy - 33, 3, 2, sh(skin, .85))
    R(cx - 4, fy - 42, 8, 9, skin); R(cx + 3, fy - 41, 1, 7, sh(skin, .86)); s.put(cx - 5, fy - 38, skin)
    if face:
        s.put(cx - 2, fy - 38, 'ink'); s.put(cx + 1, fy - 38, 'ink'); R(cx - 1, fy - 35, 2, 1, sh(skin, .75))
    if L.get('glasses'):
        for gx in (cx - 3, cx):
            s.put(gx, fy - 39, 'ink'); s.put(gx + 2, fy - 39, 'ink'); s.put(gx, fy - 37, 'ink'); s.put(gx + 2, fy - 37, 'ink'); s.put(gx + 1, fy - 39, 'ink')
    if L.get('tache'): R(cx - 2, fy - 36, 4, 1, hair)
    st = L['style']
    if st == 'bald': R(cx - 4, fy - 40, 1, 4, hair); R(cx + 3, fy - 40, 1, 4, hair); R(cx - 3, fy - 42, 6, 1, sh(skin, .9))
    elif st == 'cap':
        R(cx - 5, fy - 45, 10, 4, suit); R(cx - 5, fy - 42, 10, 1, 'brass'); R(cx - 5, fy - 41, 7, 1, 'ink'); R(cx - 4, fy - 40, 1, 2, hair)
    elif st == 'bun': R(cx - 4, fy - 43, 8, 3, hair); R(cx - 4, fy - 40, 1, 3, hair); R(cx - 2, fy - 46, 4, 3, hair)
    elif st == 'bob': R(cx - 5, fy - 43, 10, 3, hair); R(cx - 5, fy - 40, 2, 6, hair); R(cx + 3, fy - 40, 2, 6, hair)
    elif st == 'bouffant': R(cx - 5, fy - 45, 10, 5, hair); R(cx - 6, fy - 42, 2, 6, hair); R(cx + 4, fy - 42, 2, 6, hair); R(cx - 3, fy - 46, 6, 1, hair)
    elif st == 'curly':
        for i in range(12): R(cx - 5 + (i % 6) * 2, fy - 45 + (i // 6) * 2 + (i % 2), 2, 2, hair if i % 3 else sh(hair, .88))
        R(cx - 5, fy - 41, 1, 3, hair); R(cx + 4, fy - 41, 1, 3, hair)
    elif st == 'crew': R(cx - 4, fy - 43, 8, 2, hair); R(cx - 4, fy - 41, 1, 2, hair)
    elif st == 'slick': R(cx - 4, fy - 44, 8, 3, hair); R(cx - 4, fy - 41, 1, 3, hair); R(cx + 1, fy - 44, 3, 1, sh(hair, 1.6))
    elif st == 'messy': R(cx - 4, fy - 44, 8, 3, hair); R(cx - 4, fy - 41, 1, 3, hair); s.put(cx + 2, fy - 45, hair); s.put(cx - 2, fy - 45, hair); R(cx - 3, fy - 41, 3, 1, hair)
    else: R(cx - 4, fy - 44, 8, 3, hair); R(cx - 4, fy - 41, 1, 3, hair); R(cx + 2, fy - 41, 2, 1, hair)

# --- furniture ------------------------------------------------------------------------
def grain(base, dark):
    return lambda a, b: dark if h(math.floor(a * 40), math.floor(b / 3)) < .12 else base
def desk(s, x, y):  # walnut desk, two tiles long, with a drawer pedestal
    for lx, ly in ((x + .05, y + .05), (x + 1.85, y + .05), (x + .05, y + .8), (x + 1.85, y + .8)):
        s.box(lx, ly, .1, .1, 0, 20, 'brass', 'mustard_d', 'mustard_d')
    s.box(x + 1.2, y + .1, .7, .75, 4, 16, 'walnut', grain('walnut', 'tobacco'), lambda a, b: 'brass' if (b in (5, 11) and .4 < a < .6) else ('tobacco' if b in (7, 8) else 'walnut'))
    s.box(x, y, 2, .95, 20, 3, grain('walnut_l', 'walnut'), 'tobacco', 'tobacco')
def chair(s, x, y, seat='mustard', back=True):  # lounge chair, splayed teak legs
    for lx, ly in ((x + .1, y + .1), (x + .75, y + .1), (x + .1, y + .75), (x + .75, y + .75)):
        s.box(lx, ly, .08, .08, 0, 8, 'teak', 'teak', 'walnut')
    s.box(x + .05, y + .05, .85, .85, 8, 5, seat, sh(seat, .8), sh(seat, .7))
    if back: s.box(x + .05, y + .05, .85, .18, 13, 13, sh(seat, 1.05), sh(seat, .85), sh(seat, .72))
def tulip(s, x, y, top='linen'):  # pedestal table
    cx, cy = s.S(x + .5, y + .5)
    s.ell(cx, cy, 10, 5, 'steel_l'); s.rect(cx - 1, cy - 16, 3, 16, 'linen'); s.put(cx + 1, cy - 10, 'plaster_d')
    s.ell(cx, cy - 18, 15, 8, 'plaster_d'); s.ell(cx, cy - 19, 15, 8, top)
    return cx, cy - 19
def plant(s, x, y):
    cx, cy = s.S(x + .5, y + .5)
    s.ell(cx, cy, 8, 4, 'terracotta_d'); s.rect(cx - 8, cy - 14, 16, 14, 'terracotta'); s.rect(cx + 3, cy - 14, 5, 14, 'terracotta_d')
    s.ell(cx, cy - 14, 8, 4, 'tobacco')
    for i in range(16):
        a = h(i, 7) * 6.28; r = 3 + h(i, 8) * 9; lx, ly = cx + math.cos(a) * r, cy - 22 - h(i, 9) * 22
        s.line((cx, cy - 15), (lx, ly), 'leaf_d'); s.ell(int(lx), int(ly), 3, 2, 'leaf' if i % 3 else 'leaf_d')
def cabinet(s, x, y):  # steel file, olive enamel
    s.box(x, y, .5, .5, 0, 40, 'olive', lambda a, b: 'olive_d' if b % 13 == 0 else ('steel_l' if (b % 13 == 7 and .35 < a < .65) else 'olive'), 'olive_d')
def drafting(s, x, y):
    # steel trestle legs, a tilted board, paper, and a parallel rule
    s.box(x + .1, y + .2, .08, .6, 0, 26, 'slate', 'slate', 'charcoal'); s.box(x + 1.0, y + .2, .08, .6, 0, 26, 'slate', 'slate', 'charcoal')
    s.box(x + .1, y + .45, 1, .08, 10, 3, 'slate', 'slate', 'charcoal')
    a = s.S(x, y, 34); b = s.S(x + 1.2, y, 34); c = s.S(x + 1.2, y + .9, 24); d = s.S(x, y + .9, 24)
    s.d.polygon([a, b, c, d], col('cream')); s.d.line([d, c], col('walnut'), 2); s.d.line([a, b], col('walnut'))
    p = [s.S(x + .25, y + .1, 33), s.S(x + 1.0, y + .1, 33), s.S(x + 1.0, y + .75, 26), s.S(x + .25, y + .75, 26)]
    s.d.polygon(p, col('linen'))
    for i in range(1, 5):
        t = i / 5; u = s.S(x + .3, y + .1 + .65 * t, 33 - 7 * t); v = s.S(x + .95, y + .1 + .65 * t, 33 - 7 * t); s.d.line([u, v], col('teal_l'))
    s.d.line([s.S(x + .5, y + .2, 32), s.S(x + .5, y + .65, 27)], col('teal'))
    s.d.line([s.S(x, y + .55, 29), s.S(x + 1.2, y + .55, 29)], col('steel'))
    s.d.line([s.S(x + .05, y + .55, 30), s.S(x + 1.15, y + .55, 30)], col('ink'))
def swivel(s, x, y):  # desk chair, seen from the front of the desk
    cx, cy = s.S(x + .5, y + .5)
    s.line((cx - 6, cy), (cx + 6, cy), 'charcoal'); s.line((cx, cy - 3), (cx, cy + 3), 'charcoal'); s.rect(cx, cy - 12, 2, 12, 'slate')
    s.box(x + .1, y + .1, .8, .8, 12, 4, 'olive', 'olive_d', 'olive_d')
    s.box(x + .1, y + .1, .8, .15, 16, 16, 'olive', 'olive_d', 'olive_d')
def stool(s, x, y):
    cx, cy = s.S(x + .5, y + .5)
    s.line((cx - 5, cy), (cx, cy - 18), 'slate'); s.line((cx + 5, cy), (cx, cy - 18), 'charcoal'); s.line((cx, cy + 3), (cx, cy - 18), 'slate')
    s.ell(cx, cy - 19, 7, 3, 'terracotta_d'); s.ell(cx, cy - 20, 7, 3, 'terracotta')
def model(s, x, y):  # an architect's model on a plinth: a slab tower with a podium
    s.box(x + .1, y + .1, .8, .8, 0, 22, 'walnut_l', 'walnut', 'tobacco')
    s.box(x + .15, y + .15, .7, .7, 22, 2, 'plaster', 'plaster_d', 'plaster_d')
    s.box(x + .2, y + .25, .6, .45, 24, 6, 'linen', 'cream', 'plaster_d')
    win = lambda base: (lambda a, b: 'sky_d' if (b % 4 == 1 and fr(a * 12) < .6) else base)
    s.box(x + .35, y + .35, .3, .2, 30, 30, 'linen', win('linen'), win('plaster'))
    s.box(x + .2, y + .7, .1, .1, 24, 3, 'leaf', 'leaf_d', 'leaf_d')
def lamp(s, x, y, z=23):  # brass desk lamp, mustard shade
    cx, cy = s.S(x, y, z)
    s.ell(cx, cy, 4, 2, 'brass'); s.line((cx, cy), (cx + 3, cy - 10), 'brass'); s.line((cx + 3, cy - 10), (cx - 2, cy - 15), 'brass')
    s.d.polygon([(cx - 7, cy - 13), (cx + 1, cy - 19), (cx + 3, cy - 13), (cx - 5, cy - 9)], col('mustard'))
    s.line((cx - 5, cy - 9), (cx + 3, cy - 13), 'mustard_d')
    return (cx - 2, cy - 10)
def phone(s, x, y, z=23):
    cx, cy = s.S(x, y, z); s.rect(cx - 4, cy - 4, 8, 4, 'ink'); s.rect(cx - 5, cy - 6, 10, 2, 'charcoal'); s.put(cx, cy - 3, 'linen')
def papers(s, x, y, z=23):
    cx, cy = s.S(x, y, z)
    s.d.polygon([(cx - 8, cy), (cx, cy - 4), (cx + 8, cy), (cx, cy + 4)], col('linen')); s.line((cx - 4, cy), (cx + 2, cy - 3), 'teal_l')
    s.ell(cx + 14, cy - 1, 3, 2, 'linen'); s.put(cx + 14, cy - 1, 'tobacco')
def coatrack(s, x, y):
    cx, cy = s.S(x + .5, y + .5)
    s.line((cx - 6, cy + 2), (cx, cy - 4), 'walnut'); s.line((cx + 6, cy + 2), (cx, cy - 4), 'walnut')
    s.rect(cx, cy - 56, 2, 54, 'walnut')
    s.rect(cx - 5, cy - 48, 6, 20, 'charcoal'); s.rect(cx - 5, cy - 48, 2, 20, sh('charcoal', 1.2))
    s.ell(cx + 1, cy - 56, 7, 3, 'tobacco'); s.rect(cx - 3, cy - 61, 9, 5, 'tobacco'); s.rect(cx - 3, cy - 57, 9, 1, 'terracotta_d')
def cooler(s, x, y):
    s.box(x + .2, y + .2, .55, .55, 0, 28, 'steel_l', 'cream', 'plaster_d')
    cx, cy = s.S(x + .47, y + .47, 28)
    s.ell(cx, cy - 8, 7, 9, 'sky_d'); s.ell(cx - 1, cy - 9, 5, 7, 'sky'); s.rect(cx - 2, cy - 18, 4, 3, 'sky_d')
def console704(s, x, y):  # the operator's console, in warm grey and cream
    s.box(x, y, 1.6, .7, 0, 22, 'steel_l', lambda a, b: 'steel' if b < 3 else 'steel_l', 'steel')
    def panel(a, b):
        if b < 2 or b > 15: return 'cream'
        if b % 4 == 2 and fr(a * 20) < .5: return 'mustard' if h(math.floor(a * 20), b) < .35 else 'teak'
        return 'cream'
    s.box(x + .05, y + .05, 1.5, .25, 22, 18, 'steel_l', panel, 'steel')
def tape(s, x, y):
    def front(a, b):
        for cz in (52, 30):
            for ca in (.25, .75):
                d = math.hypot((a - ca) * 64 * .5, b - cz)
                if d < 2: return 'ink'
                if d < 7: return 'charcoal' if h(math.floor(math.atan2(b - cz, a - ca) * 3), 1) < .5 else 'slate'
                if d < 8: return 'steel'
        if 18 < b < 64: return 'sky_d' if b > 20 else 'steel'
        return 'steel_l' if b > 6 else 'steel'
    s.box(x, y, .9, .7, 0, 72, 'steel_l', front, 'steel')

# --- the sheet ------------------------------------------------------------------------
FONT = ImageFont.load_default()
def label(img, x, y, t, c='tobacco'): ImageDraw.Draw(img).text((x, y), t, fill=col(c), font=FONT)

def office(evening=False):
    global NIGHT; NIGHT = evening
    s = Scene(500, 330, 200, 104, bg='cream')
    W, H = 6, 5
    s.floor(0, 0, W, H, parquet)
    s.floor(1.6, 1.8, 4.6, 4.2, rug(1.6, 1.8, 4.6, 4.2))
    # slab edge
    s.faceY(0, W, H, -6, 0, lambda a, b: 'walnut'); s.faceX(0, H, W, -6, 0, lambda a, b: 'tobacco')
    # back walls: window wall on the right, panelled wall on the left with a drawing and a door
    s.faceY(0, W, 0, 0, WALL, lambda t, z: window(t, z, 1.0))
    art = frame_art(2.4, 58, 44, 30)
    def left(t, z):
        if 3.55 < t < 4.45 and z < 70:  # door
            if t < 3.62 or t > 4.38 or z > 66: return sh('walnut', .85)
            if 3.95 < t < 4.05 and 34 < z < 37: return 'brass'
            return sh('teak', .85) if fr(t * 4) > .06 else sh('walnut_l', .85)
        if abs(t - .9) * 64 < 8 and abs(z - 66) < 8:  # clock
            r = math.hypot((t - .9) * 64 * .55, z - 66)
            if r < 6: return 'ink' if (abs(z - 66) < 1 and t > .9) or (abs((t - .9) * 64) < .8 and z > 66) else 'linen'
            if r < 7.5: return 'brass'
        a = art(t, z, lambda tt, zz: None)
        return a if a else plaster(t, z, .9)
    s.faceX(0, H, 0, 0, WALL, lambda t, z: left(H - t, z))
    # wall caps
    s.d.line([s.S(0, H, WALL), s.S(0, 0, WALL), s.S(W, 0, WALL)], col('walnut'), 2)
    # furniture, back to front
    cabinet(s, 0.1, 0.1); cabinet(s, 0.65, 0.1)
    drafting(s, 2.3, .15); stool(s, 2.8, 1.0)
    plant(s, 5.0, 0.1)
    coatrack(s, 0.15, 1.9)
    swivel(s, 2.75, 1.75)
    desk(s, 2.2, 2.4)
    lp = lamp(s, 2.45, 2.65); phone(s, 3.9, 2.7); papers(s, 3.2, 2.85)
    
    model(s, 5.0, 2.0)
    chair(s, 4.0, 3.9, 'mustard'); tx, ty = tulip(s, 5.0, 3.9)
    s.rect(tx - 3, ty - 4, 6, 4, 'linen'); s.rect(tx - 3, ty - 4, 6, 1, 'tobacco')  # a coffee cup on the table
    person(s, *s.S(2.95, 1.05), LOOK['nick'])
    person(s, *s.S(.5, 3.6), LOOK['dee'])
    if evening:
        im = s.im; px = im.load(); w, hh = im.size
        glows = [(lp[0], lp[1] + 14, 95, 1.0), (s.S(2.9, 1.0, 30)[0], s.S(2.9, 1.0, 30)[1], 60, .5)]
        for y in range(hh):
            for x in range(w):
                r, g, b = px[x, y]
                if (r, g, b) in (col('cream'), LIT): continue
                k = 0
                for gx, gy, rad, st in glows:
                    d = math.hypot(x - gx, (y - gy) * 1.6) / rad
                    k = max(k, st * max(0, 1 - d))
                B = ((0, 8, 2, 10), (12, 4, 14, 6), (3, 11, 1, 9), (15, 7, 13, 5))
                k = min(1, math.floor(k * 4 + B[y % 4][x % 4] / 16) / 4)  # banded light, ordered dither between bands
                lr, lg, lb = .42 + .62 * k, .40 + .52 * k, .52 + .30 * k
                px[x, y] = (min(255, int(r * lr)), min(255, int(g * lg)), min(255, int(b * lb)))
    return s.im

def sheet():
    W = 1100
    img = Image.new('RGB', (W, 1300), col('cream'))
    d = ImageDraw.Draw(img)
    label(img, 20, 14, 'FLOOR 22  -  ART CONCEPT  -  civilian mid-century, 64x32 module, walls 88 px, people 44 px', 'terracotta_d')
    # palette
    label(img, 20, 40, 'PALETTE: warm woods and plaster first; mustard, olive, terracotta; teal as the accent; steel only for machines')
    for i, (k, v) in enumerate(PAL.items()):
        x, y = 20 + (i % 16) * 66, 58 + (i // 16) * 34
        d.rectangle((x, y, x + 60, y + 18), col(k)); label(img, x, y + 20, k, 'tobacco')
    # floors
    label(img, 20, 136, 'FLOORS')
    floors = [('oak strip parquet: offices', parquet), ('rug: Nick, partners', rug(0, 0, 2, 2)), ('flecked lino: drafting room', lino('plaster', ['teal', 'terracotta', 'tobacco'])),
              ('olive lino: typing pool', lino('olive', ['plaster_d', 'olive_d', 'mustard'])), ('terrazzo: lobbies', terrazzo), ('check lino: pantry, kitchen', checks)]
    for i, (n, t) in enumerate(floors):
        s = Scene(170, 80, 85, 8); s.floor(0, 0, 2, 2, t)
        img.paste(s.im, (20 + i * 178, 152)); label(img, 24 + i * 178, 234, n)
    # walls
    label(img, 20, 258, 'WALLS: teak wainscot and cream plaster; windows with venetian blinds; doors in teak')
    names = ['plain: wainscot and plaster', 'window, blinds half down', 'window, blinds down', 'with a framed elevation']
    for i, f in enumerate([plaster, window, lambda t, z: window(t, z, open_=.05), frame_art_wall]):
        s = Scene(140, 160, 4, 120); s.faceY(0, 2, 0, 0, WALL, f)
        img.paste(s.im, (20 + i * 178, 274)); label(img, 24 + i * 178, 420, names[i])
    # furniture
    label(img, 20, 440, 'FURNITURE')
    s = Scene(1060, 340, 40, 60)
    items = [(desk, 'walnut desk'), (chair, 'lounge chair'), (lambda s, x, y: tulip(s, x, y), 'tulip table'), (plant, 'rubber plant'), (cabinet, 'file'),
             (drafting, 'drafting table'), (stool, 'stool'), (model, 'model'), (coatrack, 'coat rack'), (cooler, 'water cooler'), (console704, '704 console'), (tape, 'tape unit')]
    x, row = 0, 0
    for f, n in items:
        if x > 14: x, row = 0, 1; s.oy += 170
        f(s, x, -x); label(s.im, s.S(x, -x)[0] - 10, s.oy + 90, n)
        x += 1.45 if f not in (desk, drafting, console704) else 2.4
    img.paste(s.im, (20, 456))
    # people
    label(img, 20, 810, 'THE CAST: one colour each, so you can pick them out across a room')
    s = Scene(1060, 80, 0, 0)
    for i, (k, L) in enumerate(LOOK.items()):
        cx = 40 + i * 92; person(s, cx, 66, L); label(s.im, cx - 18, 68, k)
    big = s.im.crop((0, 0, 1060, 80))
    img.paste(big, (20, 826))
    # scenes
    label(img, 20, 920, "SCENE: Nick's office on 21, day (left) and evening (right)")
    img.paste(office(False), (20, 940)); img.paste(office(True), (560, 940))
    img = img.crop((0, 0, W, 1280))
    img.save(OUT / 'concept.png')
    img.resize((W * 2, img.height * 2), Image.NEAREST).save(OUT / 'concept@2x.png')

def frame_art_wall(t, z):
    a = frame_art(1.0, 58, 44, 30)(t, z, lambda tt, zz: None)
    return a if a else plaster(t, z)

if __name__ == '__main__':
    sheet()
    office(False).resize((1000, 660), Image.NEAREST).save(OUT / 'office-day@2x.png')
    office(True).resize((1000, 660), Image.NEAREST).save(OUT / 'office-evening@2x.png')
