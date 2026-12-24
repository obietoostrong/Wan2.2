"""Original silhouette art, drawn in code. Every scene works in 16:9 and 9:16."""
import math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

SERIF = "/usr/share/fonts/truetype/liberation/LiberationSerif-%s.ttf"
def font(px, style="Bold"):
    return ImageFont.truetype(SERIF % style, px)

INK = (6, 8, 14, 255)
AMBER = (255, 190, 92)

def gradient(w, h, stops):
    y = np.linspace(0, 1, h)
    xs = [s[0] for s in stops]
    col = np.stack([np.interp(y, xs, [s[1][c] for s in stops]) for c in range(3)], 1)
    return Image.fromarray(np.repeat(col[:, None], w, 1).astype(np.uint8)).convert("RGBA")

def glow(img, x, y, r, color, alpha=1.0):
    r = max(int(r), 2)
    yy, xx = np.mgrid[-r:r, -r:r] / r
    a = np.clip(1 - np.sqrt(xx**2 + yy**2), 0, 1) ** 2 * 255 * alpha
    g = np.zeros((2*r, 2*r, 4), np.uint8)
    g[..., :3] = color
    g[..., 3] = a.astype(np.uint8)
    layer = Image.new("RGBA", img.size)
    layer.paste(Image.fromarray(g), (int(x)-r, int(y)-r))
    img.alpha_composite(layer)

def ridge(d, w, h, base, amp, color, seed):
    rng = random.Random(seed)
    pts, y = [(0, h)], base
    for i in range(33):
        y = base + (y - base)*0.6 + rng.uniform(-amp, amp)
        pts.append((i*w/32, y))
    d.polygon(pts + [(w, h)], fill=color)

def stars(img, w, h, n, seed):
    rng = random.Random(seed); d = ImageDraw.Draw(img)
    for _ in range(n):
        x, y, r = rng.random()*w, rng.random()**1.6*h*0.55, rng.choice([1, 1, 1, 2])
        d.ellipse((x, y, x+r, y+r), fill=(220, 226, 240, rng.randint(60, 220)))

def moon(img, x, y, r):
    glow(img, x, y, r*6, (150, 170, 210), 0.35)
    ImageDraw.Draw(img).ellipse((x-r, y-r, x+r, y+r), fill=(226, 230, 222, 255))

def person(d, x, y, s, color=INK, case=False, coat=1.0):
    """Standing figure, feet at (x, y), height s."""
    d.ellipse((x-s*.085, y-s, x+s*.085, y-s*.81), fill=color)
    d.polygon([(x-s*.1, y-s*.79), (x+s*.1, y-s*.79), (x+s*.19*coat, y-s*.24), (x-s*.19*coat, y-s*.24)], fill=color)
    for dx in (-.075, .035):
        d.rectangle((x+s*dx, y-s*.26, x+s*(dx+.045), y), fill=color)
    if case:
        d.rounded_rectangle((x+s*.19, y-s*.3, x+s*.43, y-s*.12), s*.02, fill=color)

def tower(d, x, base, s, color=INK):
    d.polygon([(x-s*.14, base), (x+s*.14, base), (x+s*.075, base-s*.78), (x-s*.075, base-s*.78)], fill=color)
    d.rectangle((x-s*.11, base-s*.81, x+s*.11, base-s*.78), fill=color)
    d.rectangle((x-s*.06, base-s*.93, x+s*.06, base-s*.81), fill=(*AMBER, 255))
    for k in (-.06, -.02, .02, .055):
        d.rectangle((x+s*k, base-s*.93, x+s*k+max(2, s*.006), base-s*.81), fill=color)
    d.polygon([(x-s*.085, base-s*.93), (x+s*.085, base-s*.93), (x, base-s*1.02)], fill=color)

def house(d, x, base, bw, bh, color, lit=False):
    d.rectangle((x, base-bh, x+bw, base), fill=color)
    d.polygon([(x-bw*.08, base-bh), (x+bw*1.08, base-bh), (x+bw*.5, base-bh-bw*.45)], fill=color)
    for k in (.18, .62):
        d.rectangle((x+bw*k, base-bh*.7, x+bw*(k+.2), base-bh*.4), fill=(*AMBER, 255) if lit else (38, 44, 60, 255))

NIGHT = [(0, (5, 8, 22)), (.55, (24, 38, 68)), (.75, (66, 80, 108)), (1, (20, 24, 34))]
DUSK = [(0, (24, 22, 52)), (.45, (92, 62, 96)), (.68, (214, 128, 92)), (1, (50, 34, 38))]
DAWN = [(0, (46, 58, 82)), (.5, (134, 140, 152)), (.68, (206, 190, 170)), (1, (80, 72, 66))]

def build(scene, W, H):
    """Return (static RGBA background, effect dict). u = unit size."""
    u = min(W, H); tall = H > W
    img = gradient(W, H, NIGHT); d = ImageDraw.Draw(img); fx = {"dust": 70}
    hz = H*.70

    if scene in ("lighthouse", "lighthouse_close", "night", "title", "end"):
        stars(img, W, H, 500, 3)
        close = scene == "lighthouse_close"
        if scene != "lighthouse_close": moon(img, W*.18, H*.17, u*.045)
        d = ImageDraw.Draw(img)
        ridge(d, W, H, hz, u*.012, (22, 30, 48, 255), 1)
        tx = W*(.5 if close or tall else .7); base = H*(1.12 if close else .76); s = H*(.95 if close else .46)
        if tall and not close: s = W*.85
        if scene == "night":
            tx, base, s = W*.78, hz+u*.02, u*.3
        ly = base - s*.87
        glow(img, tx, ly, s*.5, AMBER, .55)
        d = ImageDraw.Draw(img)
        tower(d, tx, base, s)
        ridge(d, W, H, H*.82, u*.015, (10, 13, 22, 255), 2)
        ridge(d, W, H, H*.93, u*.02, INK, 4)
        if scene == "night":
            wx, wy, ww, wh = W*.14, H*.24, W*(.5 if tall else .34), H*.52
            d.rectangle((0, 0, wx, H), fill=INK); d.rectangle((0, 0, W, wy), fill=INK)
            d.rectangle((0, wy+wh, W, H), fill=INK); d.rectangle((W*.93, 0, W, H), fill=INK)
            d.rectangle((wx+ww, wy, wx+ww+u*.02, wy+wh), fill=INK)
            person(d, wx+ww*.55, H*1.02, H*.6)
        fx["beam"] = (tx, ly, W*1.3)
        fx["fog"] = .35
    elif scene in ("road", "road_night"):
        night = scene == "road_night"
        img = gradient(W, H, NIGHT if night else DUSK); stars(img, W, H, 350 if night else 60, 7)
        d = ImageDraw.Draw(img)
        ridge(d, W, H, H*.66, u*.02, (38, 30, 52, 255), 5)
        if night:
            tower(d, W*.52, H*.67, u*.24); fx["beam"] = (W*.52, H*.67-u*.21, W)
        ridge(d, W, H, H*.70, u*.006, (18, 16, 28, 255), 6)
        d.polygon([(W*.515, H*.70), (W*.525, H*.70), (W*.82, H), (W*.18, H)], fill=(48, 40, 56, 255))
        for i in range(8):
            px = W*(.56 + i*.055); ph = u*(.05 + i*.022); py = H*.70 + i*H*.03
            d.rectangle((px, py-ph, px+u*.006, py), fill=INK)
        person(d, W*.46, H*.93, u*.3, case=not night)
        fx["fog"] = .3
    elif scene == "village":
        img = gradient(W, H, DAWN); d = ImageDraw.Draw(img)
        ridge(d, W, H, H*.55, u*.02, (96, 98, 112, 255), 8)
        rng = random.Random(11)
        for row, col, base in ((0, (62, 64, 78, 255), H*.68), (1, (28, 30, 40, 255), H*.80)):
            x = -u*.05
            while x < W:
                bw = u*rng.uniform(.13, .2)
                house(d, x, base, bw, u*rng.uniform(.12, .2)*(1+row*.2), col); x += bw*1.3
        d.rectangle((0, H*.80, W, H), fill=(52, 50, 54, 255))
        d.ellipse((W*.5-u*.2, H*.85, W*.5+u*.2, H*.93), fill=(24, 24, 30, 255))
        d.rectangle((W*.5-u*.03, H*.76, W*.5+u*.03, H*.89), fill=(24, 24, 30, 255))
        person(d, W*.3, H*.92, u*.24, case=True)
        fx["fog"] = .45
    elif scene == "salt":
        img = gradient(W, H, [(0, (44, 46, 58)), (1, (22, 22, 30))]); d = ImageDraw.Draw(img)
        d.rectangle((W*.2, 0, W*.8, H*.62), fill=(14, 14, 20, 255))
        d.rectangle((W*.23, H*.04, W*.77, H*.62), fill=(48, 34, 30, 255))
        d.ellipse((W*.68, H*.34, W*.68+u*.03, H*.34+u*.03), fill=(*AMBER, 255))
        d.polygon([(W*.14, H*.62), (W*.86, H*.62), (W*.92, H*.74), (W*.08, H*.74)], fill=(92, 92, 100, 255))
        rng = random.Random(5)
        for _ in range(9000):
            x = rng.gauss(W*.5, W*.2); y = H*.62 + abs(rng.gauss(0, H*.04)); r = rng.choice([1, 2, 2, 3])
            d.ellipse((x, y, x+r*2, y+r), fill=(232, 236, 240, rng.randint(90, 255)))
    elif scene in ("letter", "logbook"):
        img = gradient(W, H, [(0, (20, 14, 14)), (1, (44, 28, 20))])
        glow(img, W*.5, H*.45, u*1.1, AMBER, .5); d = ImageDraw.Draw(img)
        pw, ph = (W*.82, H*.52) if tall else (W*.54, H*.82)
        x0, y0 = (W-pw)/2, H*(.2 if tall else .06)
        d.rectangle((x0+u*.02, y0+u*.02, x0+pw+u*.02, y0+ph+u*.02), fill=(10, 6, 6, 160))
        d.rectangle((x0, y0, x0+pw, y0+ph), fill=(208, 190, 152, 255))
        if scene == "logbook":
            d.line((W*.5, y0, W*.5, y0+ph), fill=(120, 100, 76, 255), width=max(3, int(u*.006)))
        rng = random.Random(9 if scene == "letter" else 10)
        cols = [(x0+pw*.06, pw*.38), (x0+pw*.56, pw*.38)] if scene == "logbook" else [(x0+pw*.1, pw*.8)]
        for cx, cw in cols:
            y = y0+ph*.1
            while y < y0+ph*.88:
                x = cx; end = cx+cw*rng.uniform(.6, 1)
                while x < end:
                    n = rng.randint(3, 9); step = u*.006
                    d.line([(x+i*step, y+math.sin(i*2.1+rng.random())*u*.006) for i in range(n)], fill=(52, 34, 34, 255), width=2)
                    x += n*step + u*.014
                y += u*.045
    elif scene == "house":
        img = gradient(W, H, [(0, (16, 17, 26)), (1, (26, 22, 26))])
        d = ImageDraw.Draw(img)
        wx, wy, wr = W*.72, H*.34, u*.14
        d.rectangle((wx-wr, wy-wr, wx+wr, wy+wr), fill=(46, 64, 98, 255))
        d.line((wx, wy-wr, wx, wy+wr), fill=INK, width=int(u*.012)); d.line((wx-wr, wy, wx+wr, wy), fill=INK, width=int(u*.012))
        for cx, cy, r in ((W*.2, H*.24, u*.075), (W*.44, H*.17, u*.05)):
            d.ellipse((cx-r, cy-r, cx+r, cy+r), fill=(170, 164, 148, 255))
            for ang, ln in ((277, .5), (84, .75)):   # 9:14
                a = math.radians(ang)
                d.line((cx, cy, cx+math.sin(a)*r*ln, cy-math.cos(a)*r*ln), fill=INK, width=max(3, int(r*.08)))
        glow(img, W*.5, H*.6, u*.5, AMBER, .3); d = ImageDraw.Draw(img)
        d.rectangle((W*.2, H*.73, W*.8, H*.76), fill=INK)
        for k in (.24, .74): d.rectangle((W*k, H*.76, W*k+u*.02, H), fill=INK)
        d.ellipse((W*.38-u*.06, H*.73-u*.3, W*.38+u*.06, H*.73-u*.18), fill=INK)
        d.pieslice((W*.38-u*.14, H*.73-u*.2, W*.38+u*.14, H*.73+u*.18), 180, 360, fill=INK)
        d.rectangle((W*.56, H*.73-u*.05, W*.56+u*.03, H*.73), fill=(*AMBER, 255))
    elif scene == "well":
        img = gradient(W, H, DAWN); d = ImageDraw.Draw(img)
        ridge(d, W, H, H*.52, u*.035, (104, 100, 112, 255), 12)
        for i in range(4):
            y = H*(.56+i*.025); d.line((0, y, W, y+u*.004), fill=(150, 140, 134, 255), width=3)
        ridge(d, W, H, H*.72, u*.01, (44, 40, 46, 255), 13)
        cx = W*.55
        d.rectangle((cx-u*.14, H*.72, cx+u*.14, H*.85), fill=INK)
        for k in (-.13, .11): d.rectangle((cx+u*k, H*.72-u*.26, cx+u*(k+.02), H*.72), fill=INK)
        d.polygon([(cx-u*.18, H*.72-u*.25), (cx+u*.18, H*.72-u*.25), (cx, H*.72-u*.36)], fill=INK)
        d.line((cx, H*.72-u*.27, cx, H*.72-u*.07), fill=INK, width=4)
        d.rectangle((cx-u*.03, H*.72-u*.08, cx+u*.03, H*.72-u*.02), fill=INK)
        person(d, cx-u*.3, H*.87, u*.27, coat=1.6); person(d, cx+u*.29, H*.87, u*.3)
        d.rectangle((0, H*.87, W, H), fill=(20, 18, 24, 255))
        fx["fog"] = .35
    elif scene == "sea":
        stars(img, W, H, 420, 21); moon(img, W*.5, H*.2, u*.05)
        fx["water"] = (H*.62, 1.0)
        d = ImageDraw.Draw(img); d.rectangle((0, H*.62, W, H), fill=(8, 22, 36, 255))
        d.line((0, H*.62, W, H*.62), fill=(214, 230, 240, 255), width=max(3, int(u*.005)))
    elif scene == "underwater":
        img = gradient(W, H, [(0, (40, 122, 118)), (.5, (12, 62, 72)), (1, (3, 16, 24))]); d = ImageDraw.Draw(img)
        x = W*.5
        d.rectangle((x-u*.08, H*.66, x+u*.08, H), fill=(5, 28, 36, 255))
        d.polygon([(x-u*.1, H*.66), (x+u*.1, H*.66), (x, H*.4)], fill=(5, 28, 36, 255))
        d.line((x, H*.4, x, H*.35), fill=(5, 28, 36, 255), width=5); d.line((x-u*.02, H*.37, x+u*.02, H*.37), fill=(5, 28, 36, 255), width=5)
        for i, bx in enumerate((-.02, .14, .66, .8)):
            house(d, W*bx, H*.97, u*.17, u*.13, (4, 22, 30, 255))
        fx["kelp"] = True; fx["rays"] = True; fx["bubbles"] = 60; fx["dust"] = 200
    elif scene == "door":
        stars(img, W, H, 250, 31); d = ImageDraw.Draw(img)
        d.polygon([(W*.1, H), (W*.9, H), (W*.78, 0), (W*.22, 0)], fill=(22, 26, 36, 255))
        for i in range(1, 16):
            d.line((W*.1, H*i/16, W*.9, H*i/16), fill=(14, 17, 26, 255), width=3)
        dw, top = u*.2, H*.36
        d.pieslice((W*.5-dw, top, W*.5+dw, top+2*dw), 180, 360, fill=(44, 30, 26, 255))
        d.rectangle((W*.5-dw, top+dw, W*.5+dw, H*.86), fill=(44, 30, 26, 255))
        d.line((W*.5+dw*.55, top+dw*.3, W*.5+dw*.55, H*.86), fill=(*AMBER, 255), width=max(3, int(u*.006)))
        f = font(int(u*.028))
        for i, n in enumerate(["EDITH", "THOMAS", "JUNE", "MAREN", "W"]):
            d.text((W*.5-dw*1.15, H*.5+i*u*.05), n, font=f, anchor="ra", fill=(150, 150, 160, 255) if n != "W" else (232, 226, 205, 255))
        d.rectangle((0, H*.86, W, H), fill=INK)
        person(d, W*.5-dw*.2, H*.95, u*.34)
        fx["fog"] = .3
    elif scene == "stairs":
        img = gradient(W, H, [(0, (26, 24, 30)), (1, (8, 10, 16))])
        cx, cy = W*.5, H*.42
        glow(img, cx, cy, u*.45, AMBER, .75); d = ImageDraw.Draw(img)
        R = max(W, H)*.72
        for i in range(70):
            a = i*.42; r = R*(.94**i); r2 = r*.6
            shade = int(14 + i*1.1)
            d.polygon([(cx+math.cos(a)*r, cy+math.sin(a)*r), (cx+math.cos(a+.36)*r, cy+math.sin(a+.36)*r),
                       (cx+math.cos(a+.36)*r2, cy+math.sin(a+.36)*r2), (cx+math.cos(a)*r2, cy+math.sin(a)*r2)],
                      fill=(shade, shade-2, shade+6, 255))
    elif scene == "lamp":
        stars(img, W, H, 200, 41); d = ImageDraw.Draw(img)
        d.rectangle((0, H*.62, W, H), fill=(10, 24, 38, 255))
        lx, ly = W*.62, H*.42
        glow(img, lx, ly, u*.75, AMBER, .9); d = ImageDraw.Draw(img)
        for i in range(9):
            r = u*(.2 - i*.02)
            d.ellipse((lx-r*.72, ly-r, lx+r*.72, ly+r), outline=(255, 214+i*4, 140+i*10, 255), width=max(2, int(u*.008)))
        d.rectangle((lx-u*.14, ly+u*.2, lx+u*.14, H*.86), fill=INK)
        for k in range(6):
            d.rectangle((W*k/5-u*.012, 0, W*k/5+u*.012, H), fill=INK)
        d.rectangle((0, 0, W, H*.08), fill=INK); d.rectangle((0, H*.86, W, H), fill=INK)
        person(d, W*.3, H*.9, u*.55, coat=1.15)
        fx["beam"] = (lx, ly, W*1.2); fx["drips"] = (W*.3, H*.9, u*.55)
    else:
        raise ValueError(scene)
    return img, fx
