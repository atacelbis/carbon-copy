"""FLOOR 22 | Pixel kit drawn the Carbon Copy way.

Same module and method as Carbon Copy's art.py: one 50x25 diamond per bay,
uprights three times the panel width (walls 75 px), figures about 51 px tall,
everything built from block/face/top on the native pixel grid, with no
outlines and flat tones. The palette is Carbon Copy's, plus warm civilian
colours from index 64 on.

Run: python3 floor22/art/kit.py   (writes floor22/art/*.png)
"""
from PIL import Image, ImageDraw
from pathlib import Path
import re

OUT = Path(__file__).parent
ROOT = OUT.parent.parent

# Carbon Copy's 64 colours, then the civilian additions.
pal = """1d2635 232e41 344053 485469 636d7b 8b9097 aaa9a5 bfb8aa
414955 676e7f 9b9188 bfb9ad d9ceba eee3cc f5f1d9 fffbe8
733e42 974043 b64242 d9564e ed7465 f7957c eeb982 f6dc9a
30394a 344863 4a6481 66829c 8fa7be b1becc d6dce5 e6e7e8
203c40 315951 417566 518573 629681 89b49a caf1be fffbe8
513736 77483c 976251 bf8866 d6ae81 efc599 f2ce9f f4ead3
afa698 677894 d5cec1 777f8a 95aca9 364e56 608671 385e67
bc8a46 dca35a f2c87a 8c6552 cda175 455765 668794 aec5c5
c99a62 dcb57e b2804e 7d7a3a 5d5b2d 9c9752 b8573a 8a3f2a
d4774f d4a23c a87c26 e9ddc2 d3c3a0 b7a47f 3f8a84 7bbcae
6a9a4a 3e6234 2f3a4f c97a6a cfe3e0 9fc2c8 e0cfae 6b4a33""".split()
P = [tuple(bytes.fromhex(x)) for x in pal]
OAK, OAK_L, OAK_D, OLIVE, OLIVE_D, OLIVE_L, TERRA, TERRA_D = range(64, 72)
TERRA_L, MUSTARD, MUSTARD_D, PLASTER, PLASTER_D, PLASTER_DD, TEAL, TEAL_L = range(72, 80)
LEAF, LEAF_D, NAVY, ROSE, SKY, SKY_D, LINEN_D, TOBACCO = range(80, 88)

# --- Carbon Copy's primitives ---------------------------------------------------------
def color(c): return P[c] if isinstance(c, int) else c
im = d = None
def canvas(w=50, h=108, bg=None):
    global im, d
    im = Image.new('RGBA', (w, h), color(bg) if bg is not None else (0, 0, 0, 0)); d = ImageDraw.Draw(im)
def rect(x, y, w, h, c):
    if w > 0 and h > 0: d.rectangle((x, y, x + w - 1, y + h - 1), color(c))
def dot(x, y, c): d.point((x, y), color(c))
def line(x, y, a, b, c): d.line((x, y, a, b), color(c))
def oval(x, y, w, h, c): d.ellipse((x, y, x + w - 1, y + h - 1), color(c))
src = (ROOT / 'art.py').read_text()
abc = re.search(r"abc='([^']*)'", src).group(1)
glyph = re.search(r"glyph='([^']*)'", src).group(1).split()
def text(x, y, s, c, sz=1):
    for k in s:
        if k in abc:
            for j, row in enumerate(glyph[abc.index(k)]):
                for i in range(3):
                    if int(row) & (4 >> i): rect(x + i * sz, y + j * sz, sz, sz, c)
        x += 4 * sz
assets = {}
def selout(img):
    """A 1 px outline in each edge pixel's own colour, darkened and snapped back to the palette."""
    import numpy as np
    a = np.array(img); A = a[..., 3] > 0; out = a.copy()
    pal = np.array(P, float)
    for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        src = np.roll(np.roll(a, dy, 0), dx, 1)
        m = (~A) & (src[..., 3] > 0) & (out[..., 3] == 0)
        if not m.any(): continue
        dark = src[m, :3].astype(float) * .62
        idx = ((dark[:, None, :] - pal[None]) ** 2).sum(-1).argmin(1)
        out[m, :3] = pal[idx].astype(np.uint8); out[m, 3] = 255
    return Image.fromarray(out)
def put(name, mirror=False, edge=True):
    global im
    if edge: im = selout(im)
    assets[name] = im.copy()
    if mirror: assets[name + '_L'] = im.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
PHASE = 0
def origin(x, y, h): return 25 + x - y, 81 + (x + y + PHASE) // 2 - h
def face(x, y, h, w, ht, c, left=False):
    for i in range(w):
        u, v = origin(x if left else x + i, y + i if left else y, h)
        rect(u - int(left), v, 1, ht, c)
def top(x, y, h, w, l, c):
    for i in range(w):
        for j in range(l):
            a, b = origin(x + i, y + j, h)
            rect(a - 1, b, 2, 1, c)
def block(x, y, z, w, l, h, a, b, c):
    face(x, y + l, z + h, w + 1, h, b); face(x + w, y, z + h, l, h, c, True)
    top(x, y, z + h, w, l, a)

# --- floors ------------------------------------------------------------------------
def floor_tile(name, f):
    canvas()
    for x in range(50):
        r = max(24 - x, x - 25)
        for y in range(81 + r // 2, 94 + (24 - r) // 2):
            X, Y2 = x - 25, 2 * (y - 81)
            dot(x, y, f((X + Y2) / 2, (Y2 - X) / 2, x, y))
    put('floor_' + name, edge=False)
def floors():
    def oak(u, v, x, y):  # boards five units wide, staggered joints
        b = int(v // 5)
        if v % 5 < .9: return OAK_D
        if abs((u + b * 9) % 25 - 12) < .6: return OAK_D
        return OAK_L if b % 2 else OAK
    def carpet(u, v, x, y):  # terracotta with a sparse mustard dot, like Carbon Copy's rust floor
        if x % 6 == 2 and y % 4 == 1: return TERRA_L
        return TERRA
    def lino(u, v, x, y):
        if (x * 3 + y * 5) % 23 == 0: return TEAL
        if (x * 7 + y * 3) % 31 == 0: return TERRA
        return PLASTER
    def checks(u, v, x, y): return 13 if (u < 12.5) == (v < 12.5) else TERRA
    def terrazzo(u, v, x, y):
        if (x * 5 + y * 7) % 37 == 0: return PLASTER_DD
        if (x * 11 + y * 3) % 53 == 0: return TERRA_L
        return PLASTER
    for n, f in (('oak', oak), ('carpet', carpet), ('lino', lino), ('checks', checks), ('terrazzo', terrazzo)): floor_tile(n, f)

# --- walls: 25 long, 2 deep, 75 high ------------------------------------------------
H = 75
def wall(n):
    canvas()
    def f(x, z, w, h, c): face(x, 2, z, w, h, c)
    block(0, 0, 0, 25, 2, H, PLASTER_D, PLASTER, PLASTER_DD)
    f(0, H, 25, 3, PLASTER_D)                          # cornice
    f(0, 26, 25, 22, 42); f(0, 28, 25, 2, 43)          # teak wainscot and its rail
    for x in (0, 8, 16, 24): f(x, 24, 1, 18, 41)        # panel joints
    f(0, 4, 25, 4, 41); f(0, 5, 25, 1, 40)             # skirting
    if n == 'window':
        f(0, 68, 25, 40, 41)                           # walnut frame
        f(2, 66, 21, 36, SKY)
        f(2, 49, 21, 19, SKY_D)
        for x0, w in ((2, 6), (10, 7), (19, 4)):        # the hotel across the street
            f(x0, 47, w, 17, PLASTER_DD)
            for z in range(44, 32, -4): f(x0 + 1, z, w - 2, 2, 53)
        for z in range(66, 50, -2): f(2, z, 21, 1, 14 if z % 4 else LINEN_D)   # blind, half down
        f(2, 50, 21, 1, 42)
        f(12, 68, 1, 40, 41); f(0, 30, 25, 2, 43)
    if n == 'door':
        f(1, 64, 22, 64, 41)
        f(3, 62, 18, 62, 42); f(3, 62, 18, 2, 43)
        f(6, 56, 12, 18, SKY_D); f(7, 55, 10, 16, SKY)   # frosted pane
        text_on_wall(8, 50, 'HALE')
        f(5, 32, 2, 3, 56); f(3, 4, 18, 2, 40)
    if n == 'lift':
        f(1, 64, 23, 64, 56); f(2, 63, 21, 63, 11)
        f(12, 63, 1, 63, 8); f(2, 63, 21, 1, 57)
        for x in (5, 9, 15, 19): f(x, 58, 1, 50, 10)
        f(8, 72, 9, 6, 56); f(9, 71, 7, 4, 14); f(12, 70, 1, 2, 1)  # floor dial
    if n == 'clock':
        oval(28, 30, 14, 15, 56); oval(29, 31, 12, 13, 14)
        line(35, 37, 35, 33, 1); line(35, 37, 38, 39, 1); dot(35, 37, 18)
    if n == 'picture':
        f(5, 62, 15, 20, 41); f(6, 61, 13, 18, 14)
        for x in (8, 11, 14): f(x, 56, 1, 12, TEAL_L)
        f(7, 50, 11, 1, TEAL); f(7, 57, 11, 1, TEAL_L)
    if n == 'sign':
        f(0, 62, 25, 12, 41); f(1, 61, 23, 10, 40)
        for x in range(3, 22, 3): f(x, 58, 2, 5, 57)
    if n == 'board':
        f(5, 64, 15, 26, 41); f(6, 63, 13, 24, 40)
        for z in range(60, 40, -3): f(7, z, 4 + (z % 7), 1, 14)
    put('wall_' + n, True, edge=False)
def text_on_wall(x, z, s):
    for k, ch in enumerate(s):
        if ch in abc:
            for j, row in enumerate(glyph[abc.index(ch)][:5]):
                for i in range(3):
                    if int(row) & (4 >> i):
                        u, v = origin(x + k * 2 + i * 0, 2, z - j)
                        if i == 1: dot(u, v, 1)

# --- furniture: one 25x25 bay each, as in Carbon Copy's office series -----------------------
def desk():  # walnut writing desk with drawers, blotter and a brass lamp
    canvas()
    wood = (43, 42, 40)
    for x in (2, 21):
        for y in (4, 18): block(x, y, 0, 2, 2, 16, 6, 3, 1)
    block(3, 4, 6, 19, 1, 10, *wood)
    block(16, 4, 3, 7, 15, 13, *wood)
    for z in (15, 11, 7): face(16, 19, z, 7, 1, 40); face(18, 19, z - 1, 3, 1, 57)
    block(0, 2, 16, 25, 19, 2, *wood); face(0, 21, 18, 25, 1, 44)
    top(4, 8, 18, 15, 10, OLIVE_D); top(5, 9, 18, 13, 8, OLIVE)
    top(8, 10, 18, 7, 6, 14)
    for i in (1, 3): top(9, 10 + i, 18, 4, 1, TEAL_L)
    lamp(2, 3, 18)
    block(19, 4, 18, 4, 4, 3, 2, 3, 1); face(20, 8, 25, 2, 1, 1)
    put('desk', True)
def lamp(x, y, h):
    block(x + 2, y, h, 6, 4, 1, 57, 56, 74)
    block(x + 4, y + 1, h + 1, 2, 2, 10, 57, 56, 74)
    block(x, y, h + 10, 10, 4, 3, MUSTARD, MUSTARD_D, 74)
    top(x + 1, y + 1, h + 13, 8, 2, 58)
def swivel():
    canvas()
    fab = (OLIVE_L, OLIVE, OLIVE_D)
    for x, y in [(4, 12), (20, 12), (12, 4), (12, 20)]:
        u, v = origin(x, y, 2); line(25, 88, u, v, 2); rect(u - 1, v, 3, 2, 1)
    block(11, 11, 2, 3, 3, 7, 11, 3, 1)
    block(11, 4, 9, 3, 2, 12, 5, 3, 1)
    block(5, 4, 16, 15, 3, 8, *fab); face(6, 7, 23, 13, 1, OLIVE_L)
    block(5, 5, 8, 15, 15, 3, *fab); top(6, 8, 11, 13, 11, fab[1])
    put('swivel', True)
def club(name, fab):  # lounge chair: teak frame, one cushion, splayed legs
    canvas()
    for x in (5, 19):
        for y in (5, 19):
            block(x, y, 0, 1, 1, 7, 42, 41, 40)
    block(3, 3, 7, 19, 19, 3, 43, 42, 41)
    block(4, 4, 10, 17, 4, 16, *fab); face(5, 8, 25, 15, 1, fab[0])
    block(5, 8, 10, 15, 13, 5, *fab); top(6, 9, 15, 13, 11, fab[0])
    for x in (3, 20): block(x, 5, 10, 2, 17, 7, 43, 42, 41)
    put(name, True)
def tulip():
    canvas()
    oval(17, 89, 16, 6, 10); oval(18, 89, 14, 5, 14)
    rect(24, 76, 3, 15, 14); rect(26, 76, 1, 15, 12)
    oval(13, 72, 24, 9, 12); oval(13, 71, 24, 8, 15)
    rect(28, 69, 4, 4, 14); rect(28, 69, 4, 1, 41)   # cup
    put('tulip', True)
def drafting():
    canvas()
    for x in (3, 20):
        u1, v1 = origin(x, 20, 0); u2, v2 = origin(x, 6, 0); u3, v3 = origin(x, 13, 26)
        line(u1, v1, u3, v3, 3); line(u2, v2, u3, v3, 2)
    u, v = origin(3, 13, 8); a, b = origin(20, 13, 8); line(u, v, a, b, 3)
    for j in range(16):  # a board tilting up toward the back
        top(1, 4 + j, 26 + (15 - j) // 2, 23, 1, 14 if j > 0 else 43)
    for j in range(2, 13):
        top(5, 5 + j, 26 + (15 - j) // 2, 15, 1, 15)
    for j in (5, 9): top(7, 5 + j, 26 + (15 - j) // 2, 11, 1, TEAL_L)
    top(1, 19, 26, 23, 1, 42); top(1, 14, 29, 23, 1, 1)
    block(19, 3, 33, 2, 2, 8, 57, 56, 74); block(16, 2, 41, 6, 4, 3, MUSTARD, MUSTARD_D, 74)
    put('drafting', True)
def stool():
    canvas()
    for x, y in ((8, 8), (17, 8), (12, 17)):
        a, b = origin(x, y, 0); line(a, b, 25, 76, 3)
    block(7, 7, 16, 11, 11, 3, TERRA_L, TERRA, TERRA_D)
    put('stool', True)
def bookcase():  # against a wall, facing down the y axis
    canvas()
    block(1, 2, 0, 23, 8, 60, 42, 41, 40)
    face(2, 10, 58, 21, 56, 1)
    for z0 in (56, 38, 20):
        for i in range(21):
            hgt = 12 + (i * 7) % 5
            c = [TERRA, OLIVE, NAVY, MUSTARD_D, TEAL, 13, ROSE, 43][(i * 5 + z0) % 8]
            if (i + z0) % 9 == 4: continue
            face(2 + i, 10, z0 - 16 + hgt, 1, hgt, c)
        face(2, 10, z0 - 16, 21, 2, 42)
    face(1, 10, 2, 23, 2, 40)
    put('bookcase', True)
def planchest():
    canvas()
    block(1, 3, 0, 23, 19, 22, OLIVE_L, OLIVE, OLIVE_D)
    for z in (19, 15, 11, 7): face(1, 22, z, 24, 1, OLIVE_D); face(8, 22, z - 2, 9, 1, 57)
    for k, (y, h) in enumerate(((7, 22), (12, 22), (9, 24))):  # rolled drawings
        u, v = origin(3, y, h); a, b = origin(20, y, h)
        line(u, v, a, b, 14); line(u, v - 1, a, b - 1, 15); line(u, v + 1, a, b + 1, LINEN_D)
    put('planchest', True)
def files():
    canvas()
    block(4, 5, 0, 17, 15, 48, OLIVE_L, OLIVE, OLIVE_D)
    for z in (46, 31, 16): face(4, 20, z, 18, 1, OLIVE_D); face(10, 20, z - 6, 6, 2, 11); face(11, 20, z - 9, 4, 1, 14)
    put('files', True)
def plant():  # rubber plant in a terracotta pot on brass legs
    canvas()
    for x in (19, 31): line(x, 90, x + (2 if x < 25 else -2), 82, 57)
    oval(17, 84, 16, 6, TERRA_D); rect(17, 74, 16, 12, TERRA); rect(29, 74, 4, 12, TERRA_D); rect(17, 74, 2, 12, TERRA_L)
    oval(17, 71, 16, 6, TOBACCO)
    rect(24, 50, 2, 24, LEAF_D)
    for x, y, w in ((15, 64, 10), (26, 60, 10), (16, 54, 9), (27, 50, 9), (18, 45, 9), (25, 41, 8), (21, 37, 8), (14, 58, 8), (29, 66, 8), (20, 49, 8)):
        oval(x, y, w, 5, LEAF_D); oval(x + 1, y, w - 2, 3, LEAF)
    put('plant', True)
def floorlamp():
    canvas()
    oval(19, 88, 12, 5, 56); rect(25, 34, 1, 56, 56); rect(26, 34, 1, 56, 74)
    for j in range(10):
        rect(20 - j // 3, 24 + j, 11 + 2 * (j // 3), 1, MUSTARD if j < 9 else MUSTARD_D)
    rect(28, 25, 3, 8, MUSTARD_D)
    put('floorlamp', True)
def model():  # the architect's model on a walnut plinth
    canvas()
    block(3, 3, 0, 19, 19, 20, 43, 42, 40)
    block(4, 4, 20, 17, 17, 2, PLASTER, PLASTER_D, PLASTER_DD)
    block(6, 9, 22, 13, 8, 5, 15, 14, 12)
    block(9, 10, 27, 6, 5, 26, 15, 14, 12)
    for z in range(51, 28, -3): face(9, 15, z, 7, 1, SKY_D); face(15, 10, z, 5, 1, SKY_D, True)
    block(6, 18, 22, 2, 2, 3, LEAF, LEAF_D, LEAF_D)
    put('model', True)
def coatrack():
    canvas()
    for x, y in ((6, 12), (19, 12), (12, 20)):
        a, b = origin(x, y, 0); line(a, b, 25, 84, 41)
    rect(25, 26, 2, 60, 41); rect(25, 26, 1, 60, 42)
    rect(19, 34, 6, 22, 4); rect(19, 34, 2, 22, 5)   # a raincoat
    oval(19, 22, 14, 5, TOBACCO); rect(21, 17, 10, 7, TOBACCO); rect(21, 22, 10, 1, TERRA_D)
    put('coatrack', True)
def counter(name='counter', prop=None):  # reception: walnut fascia on the visitor side
    canvas()
    block(1, 3, 1, 22, 14, 16, 42, 41, 40)
    block(0, 14, 1, 25, 3, 16, 41, 40, 1)
    for x in range(1, 25, 3): face(x, 17, 16, 1, 14, 41)
    face(0, 17, 3, 25, 1, 56)
    block(0, 1, 17, 25, 16, 3, 44, 43, 40)
    if prop == 'phone': block(8, 6, 20, 8, 6, 3, 2, 1, 0); block(7, 6, 23, 10, 2, 2, 2, 1, 0)
    if prop == 'bell': oval(22, 64, 6, 4, 57); dot(24, 63, 58)
    if prop == 'flowers':
        block(10, 7, 20, 4, 4, 8, TEAL_L, TEAL, TEAL)
        for x, y in ((21, 56), (25, 54), (28, 57), (23, 52), (27, 51)): oval(x, y, 3, 3, 15 if (x + y) % 2 else LEAF)
    if prop == 'book': top(5, 5, 20, 12, 8, TERRA_D); top(6, 6, 20, 10, 6, 14)
    put(name, True)
def cooler():
    canvas()
    block(6, 6, 0, 13, 13, 30, 13, 12, 10)
    face(7, 19, 20, 11, 6, 11)
    oval(17, 32, 16, 20, SKY_D); oval(19, 33, 10, 16, SKY); rect(22, 30, 6, 4, SKY_D)
    put('cooler', True)

# --- people: Carbon Copy's figure, dressed for the firm ------------------------------------
LOOKS = {
    'nick':     dict(suit=(26, 25, 24), tie=MUSTARD, hair=40, style='short'),
    'pruitt':   dict(suit=(3, 2, 1), tie=NAVY, hair=7, style='bald', glasses=True),
    'hensley':  dict(suit=(43, 42, 41), tie=MUSTARD, hair=0, style='slick'),
    'dee':      dict(top=(ROSE, 18, 17), skirt=(3, 2), hair=0, style='bouffant', skin=(44, 43)),
    'margaret': dict(top=(28, 27, 26), skirt=(4, 3), hair=6, style='bun', glasses=True),
    'frank':    dict(shirt=True, trousers=(42, 41), tie=TERRA, hair=40, style='messy', skin=(45, 43)),
    'ruth':     dict(top=(OLIVE_L, OLIVE, OLIVE_D), skirt=(42, 41), hair=17, style='bob'),
    'arthur':   dict(suit=(48, 10, 9), turtle=1, hair=41, style='short', glasses=True),
    'teddy':    dict(suit=(11, 10, 9), tie=NAVY, hair=58, style='crew'),
    'lou':      dict(suit=(17, 16, 40), buttons=True, hair=0, style='cap', skin=(42, 41)),
    'hattie':   dict(top=(ROSE, 83, 16), skirt=(83, 16), hair=12, style='bun', glasses=True),
}
def person(name):
    canvas()
    L = LOOKS[name]
    skin, shade = L.get('skin', (45, 43))
    if 'skirt' in L:
        sk, skd = L['skirt']
        for x in (22, 27): rect(x, 82, 2, 9, skin); rect(x + 1, 82, 1, 9, shade)
        for x in (21, 27): rect(x, 91, 4, 2, 0)
        rect(20, 70, 11, 14, sk); rect(28, 70, 3, 14, skd); rect(20, 83, 11, 1, skd)
        top_ = L['top']
        rect(20, 57, 10, 2, top_[0]); rect(19, 59, 12, 12, top_[0]); rect(28, 60, 2, 11, top_[1])
        for x, sh_ in ((18, top_[0]), (29, top_[1])): rect(x, 60, 3, 13, sh_)
        rect(18, 61, 1, 10, top_[1]); rect(18, 73, 3, 3, skin); rect(29, 73, 3, 3, shade)
        rect(23, 57, 4, 2, 15)
    else:
        tr = L.get('trousers') or L['suit'][1:]
        for x in (21, 27): rect(x, 76, 3, 15, tr[0]); rect(x, 80, 1, 5, tr[1]); rect(x, 91, 4, 2, 0)
        if L.get('shirt'):
            j = (15, 14, 12)
        else:
            j = L['suit']
        rect(20, 57, 10, 2, j[0]); rect(19, 59, 12, 13, j[0]); rect(21, 61, 8, 15, j[0])
        rect(21, 64, 1, 12, j[1]); rect(28, 62, 1, 13, j[2]); rect(21, 74, 8, 2, j[1])
        for x, c in ((18, j[0]), (29, j[1])): rect(x, 60, 3, 14, c)
        rect(18, 61, 1, 11, j[1])
        if L.get('shirt'): rect(18, 69, 3, 5, skin); rect(29, 69, 3, 5, shade); rect(20, 74, 10, 1, 41)
        rect(18, 74, 3, 3, skin); rect(29, 74, 3, 3, shade)
        if L.get('turtle'): rect(23, 55, 4, 16, 1)
        elif L.get('buttons'):
            for z in (61, 65, 69): dot(22, z, 57); dot(27, z, 57)
        else:
            rect(23, 57, 4, 5, 15); rect(24, 57, 2, 13, L.get('tie', 18))
            if not L.get('shirt'): dot(22, 58, j[1]); dot(27, 58, j[1])
    rect(21, 54, 8, 5, shade)
    head(L, skin, shade)
    put('person_' + name, True)
def head(L, skin, shade):
    hair = L['hair']; st = L['style']
    if st == 'bun': oval(16, 42, 7, 8, hair)
    rect(21, 45, 10, 10, skin); rect(23, 54, 7, 2, skin)
    rect(21, 48, 2, 6, shade); rect(19, 51, 2, 2, skin); rect(23, 55, 6, 1, shade)
    if st == 'bald':
        rect(20, 46, 2, 5, hair); rect(22, 44, 8, 1, shade)
    elif st == 'cap':
        rect(20, 41, 12, 5, L['suit'][0]); rect(20, 45, 12, 1, 57); rect(27, 46, 6, 1, 0); rect(20, 46, 2, 4, hair)
    else:
        rect(20, 45, 3, 5, hair); rect(20, 43, 11, 3, hair); rect(22, 42, 8, 1, hair)
        rect(20, 44, 5, 3, hair); rect(23, 46, 1, 2, hair)
        if st == 'slick': rect(24, 45, 7, 1, hair); rect(24, 43, 4, 1, 9)
        if st == 'crew': rect(20, 43, 11, 2, hair)
        if st == 'messy': dot(28, 41, hair); dot(25, 41, hair); rect(24, 45, 4, 1, hair)
        if st == 'bun': rect(18, 46, 3, 7, hair); rect(24, 45, 7, 2, hair)
        if st == 'bob': rect(18, 45, 3, 10, hair); rect(24, 44, 8, 2, hair); rect(30, 46, 2, 7, hair)
        if st == 'bouffant': rect(19, 40, 13, 5, hair); rect(18, 44, 3, 11, hair); rect(30, 45, 2, 8, hair)
    if L.get('glasses'): rect(24, 49, 3, 1, 1); rect(28, 49, 3, 1, 1); dot(27, 49, 1)
    dot(25, 50, 0); dot(29, 50, 0)

# --- rooms, composed as Carbon Copy composes them ----------------------------------------
def xy(x, y): return 206 + (x - y) * 25, 96 + (x + y) * 25 // 2
def paste(n, x, y):
    u, v = xy(x, y); im.alpha_composite(assets[n], (u - 25, v - 93))
def scaled(name, s=3):
    im.resize((im.width * s, im.height * s), Image.Resampling.NEAREST).save(OUT / (name + '.png'))
def room(name, floor, topwall, leftwall, things, people, rug=None, out='room'):
    canvas(440, 288, 0)
    for y in range(7):
        for x in range(8):
            u, v = xy(x, y)
            if x == 7 or y == 6: im.paste(P[1], (u - 25, v - 83, u + 25, v + 25), assets['floor_' + floor])
            f = floor
            if rug and rug[0] <= x <= rug[2] and rug[1] <= y <= rug[3]: f = 'carpet'
            paste('floor_' + f, x, y)
    if rug:  # a mustard border just inside the carpet's edge
        x0, y0, x1, y1 = rug
        vt = lambda x, y: (xy(x, y)[0], xy(x, y)[1] - 12)
        t, r, b, l = vt(x0, y0), vt(x1 + 1, y0), vt(x1 + 1, y1 + 1), vt(x0, y1 + 1)
        for k in (3, 4):
            q = [(t[0], t[1] + k), (r[0] - 2 * k, r[1]), (b[0], b[1] - k), (l[0] + 2 * k, l[1])]
            for a_, b_ in zip(q, q[1:] + q[:1]): line(*a_, *b_, MUSTARD)
    for i, n in enumerate(topwall): paste('wall_' + n, i, 0)
    for j, n in enumerate(leftwall): paste('wall_' + n + '_L', 0, j)
    for side, row in enumerate((topwall, leftwall)):  # slim contact at the skirting
        for i in range(len(row)):
            u, v = xy(0, i) if side else xy(i, 0)
            for j in range(24): rect(u + (j - 2 if not side else 1 - j), v - 10 + j // 2, 1, 2, OAK_D)
    for x, y, n in things:  # one solid contact shadow per unit
        u, v = xy(x, y)
        for j in range(-8, 10):
            r = 17 - abs(j - 1) * 2
            if r > 0: rect(u - r - 3, v + j, 2 * r, 1, OAK_D if not rug or not (rug[0] <= x <= rug[2] and rug[1] <= y <= rug[3]) else TERRA_D)
    for x, y, n in people:
        u, v = xy(x, y); rect(u - 9, v - 1, 18, 3, OAK_D); rect(u - 6, v - 2, 12, 5, OAK_D)
    for x, y, n in sorted(things + [(x, y, 'person_' + n) for x, y, n in people], key=lambda a: a[0] + a[1]):
        paste(n, x, y)
    text(10, 11, 'PRUITT HENSLEY + DANE', 13); text(10, 20, '1958', MUSTARD)
    text(430 - len(name) * 4, 11, name, 13)
    im.save(OUT / (out + '.png')); scaled(out + '@3x')

def catalogue():
    global im
    canvas(504, 760, 0)
    text(12, 10, 'FLOOR 22', 14, 2); text(300, 11, 'PRUITT HENSLEY + DANE  ARCHITECTS', 11)
    text(13, 26, '1958  /  FURNISHINGS', MUSTARD); text(372, 23, '1:3 PANELS / 50 X 25 PX', 7)
    rows = [('01  /  WALLS', ['wall_window', 'wall_door', 'wall_lift', 'wall_picture', 'wall_clock', 'wall_sign', 'wall_board', 'wall_plain'],
             ['WINDOW', 'DOOR', 'LIFT', 'ELEVATION', 'CLOCK', 'NAME', 'DIRECTORY', 'PLAIN']),
            ('02  /  WORK', ['desk', 'swivel', 'drafting', 'stool', 'planchest', 'files', 'bookcase', 'model'],
             ['DESK', 'SWIVEL', 'DRAFTING', 'STOOL', 'PLAN CHEST', 'FILES', 'BOOKS', 'MODEL']),
            ('03  /  RECEPTION', ['counter_phone', 'counter_flowers', 'club_mustard', 'club_terra', 'tulip', 'floorlamp', 'plant', 'coatrack'],
             ['COUNTER', 'COUNTER B', 'LOUNGE', 'LOUNGE B', 'TULIP', 'LAMP', 'PLANT', 'COATS']),
            ('04  /  STAFF', ['person_' + n for n in ('nick', 'pruitt', 'hensley', 'dee', 'margaret', 'frank', 'ruth', 'arthur')],
             ['HALE', 'PRUITT', 'HENSLEY', 'DEE', 'ASHBY', 'FRANK', 'RUTH', 'ARTHUR']),
            ('', ['person_' + n for n in ('teddy', 'lou', 'hattie')], ['TEDDY', 'LOU', 'MRS GREENE'])]
    y = 40
    for title, mods, names in rows:
        if title: rect(12, y, 480, 1, 4); text(12, y + 5, title, 13)
        base = y + 105
        for i, n in enumerate(mods):
            x = 42 + i * 60
            im.alpha_composite(assets['floor_oak'], (x - 25, base - 93)); im.alpha_composite(assets[n], (x - 25, base - 93))
            text(x - len(names[i]) * 2, base + 15, names[i], 7)
        y = base + 28
    for i, n in enumerate(['oak', 'carpet', 'lino', 'checks', 'terrazzo']):
        im.alpha_composite(assets['floor_' + n], (15 + 52 * i, y + 8 - 81))
    for j, c in enumerate(range(64, 88)): rect(290 + j % 12 * 17, y + 6 + j // 12 * 12, 16, 11, c)
    im = im.crop((0, 0, 504, y + 40))
    scaled('catalogue', 3)

if __name__ == '__main__':
    floors()
    for n in ('plain', 'window', 'door', 'lift', 'clock', 'picture', 'sign', 'board'): wall(n)
    desk(); swivel(); club('club_mustard', (MUSTARD, MUSTARD_D, 74)); club('club_terra', (TERRA_L, TERRA, TERRA_D))
    tulip(); drafting(); stool(); bookcase(); planchest(); files(); plant(); floorlamp(); model(); coatrack(); cooler()
    counter('counter_phone', 'phone'); counter('counter_flowers', 'flowers'); counter('counter_bell', 'bell'); counter('counter_book', 'book')
    for n in LOOKS: person(n)
    catalogue()
    room('NICK HALE  21', 'oak',
         ['plain', 'window', 'window', 'window', 'window', 'plain', 'picture', 'plain'],
         ['plain', 'plain', 'clock', 'plain', 'door', 'plain', 'plain'],
         [(1, 0, 'files'), (2, 0, 'planchest'), (3, 0, 'drafting'), (7, 0, 'plant'),
          (0, 2, 'bookcase_L'), (0, 3, 'bookcase_L'), (0, 5, 'coatrack'),
          (4, 2, 'swivel'), (4, 3, 'desk'), (6, 2, 'model'), (6, 5, 'club_mustard'), (7, 5, 'tulip'), (7, 4, 'floorlamp')],
         [(3, 1, 'nick'), (2, 5, 'dee')], rug=(3, 3, 5, 5), out='office')
    room('RECEPTION  21', 'terrazzo',
         ['plain', 'sign', 'sign', 'sign', 'plain', 'window', 'window', 'window'],
         ['plain', 'lift', 'plain', 'board', 'plain', 'door', 'plain'],
         [(2, 3, 'counter_book'), (3, 3, 'counter_phone'), (4, 3, 'counter_bell'), (5, 3, 'counter_flowers'),
          (7, 0, 'cooler'), (1, 6, 'club_mustard'), (2, 6, 'tulip'), (3, 6, 'club_terra'), (6, 6, 'plant'),
          (7, 3, 'files_L'), (0, 6, 'floorlamp'), (0, 0, 'plant')],
         [(3, 2, 'margaret'), (1, 2, 'lou'), (5, 5, 'nick'), (6, 4, 'hensley'), (4, 5, 'teddy'), (2, 4, 'dee')], out='reception')
