"""'The Elf Who Unionized the Chimney'. Usage: xmas.py MODEL_DIR  (or xmas.py --preview DIR)"""
import math, os, random, sys, wave
from multiprocessing import Pool
import numpy as np
from PIL import Image, ImageDraw
import render
from art import gradient, glow, stars, moon, font, AMBER

RED, DARK, WHITE, SKIN = (196, 38, 48, 255), (24, 16, 20, 255), (244, 240, 232, 255), (236, 190, 160, 255)
GREEN, GOLD, BRICK = (44, 128, 76, 255), (255, 204, 84, 255), (128, 60, 52, 255)

def E(d, x, y, rx, ry, c): d.ellipse((x-rx, y-ry, x+rx, y+ry), fill=c)
def R(d, x0, y0, x1, y1, c): d.rectangle((x0, y0, x1, y1), fill=c)
def P(d, pts, c): d.polygon(pts, fill=c)

def santa(d, x, y, s):
    """Head and shoulders, centre of face at (x, y)."""
    E(d, x, y+s*1.25, s*1.15, s*1.0, RED); E(d, x, y, s*.6, s*.6, SKIN)
    E(d, x, y+s*.62, s*.66, s*.56, WHITE); E(d, x-s*.26, y+s*.25, s*.3, s*.16, WHITE); E(d, x+s*.26, y+s*.25, s*.3, s*.16, WHITE)
    E(d, x, y+s*.1, s*.15, s*.14, (222, 122, 108, 255))
    for k in (-.23, .23): E(d, x+s*k, y-s*.14, s*.065, s*.085, DARK)
    P(d, [(x-s*.62, y-s*.38), (x+s*.62, y-s*.38), (x+s*.85, y-s*1.25)], RED)
    R(d, x-s*.68, y-s*.52, x+s*.68, y-s*.3, WHITE); E(d, x+s*.85, y-s*1.25, s*.17, s*.17, WHITE)

def elf(d, x, y, s):
    """Feet at (x, y), height s."""
    for k in (-.1, .1):
        R(d, x+s*k-s*.035, y-s*.2, x+s*k+s*.035, y, GREEN); E(d, x+s*k*1.4, y, s*.08, s*.035, DARK)
    P(d, [(x-s*.12, y-s*.52), (x+s*.12, y-s*.52), (x+s*.22, y-s*.18), (x-s*.22, y-s*.18)], GREEN)
    R(d, x-s*.16, y-s*.33, x+s*.16, y-s*.29, GOLD)
    for k in (-1, 1): P(d, [(x+k*s*.13, y-s*.68), (x+k*s*.27, y-s*.76), (x+k*s*.14, y-s*.6)], SKIN)
    E(d, x, y-s*.65, s*.16, s*.15, SKIN)
    for k in (-.06, .06): E(d, x+s*k, y-s*.66, s*.018, s*.024, DARK)
    d.line((x-s*.05, y-s*.57, x+s*.05, y-s*.57), fill=DARK, width=max(2, int(s*.015)))
    P(d, [(x-s*.17, y-s*.74), (x+s*.17, y-s*.74), (x-s*.1, y-s*1.05)], RED); E(d, x-s*.1, y-s*1.05, s*.04, s*.04, GOLD)
    R(d, x+s*.14, y-s*.48, x+s*.38, y-s*.2, (150, 100, 60, 255)); R(d, x+s*.17, y-s*.45, x+s*.35, y-s*.23, WHITE)
    for i in range(4): R(d, x+s*.2, y-s*(.42-i*.05), x+s*.32, y-s*(.41-i*.05), DARK)

def girl(d, x, y, s, racket=True):
    for k in (-.08, .08): R(d, x+s*k-s*.03, y-s*.2, x+s*k+s*.03, y, SKIN); E(d, x+s*k, y, s*.07, s*.035, (90, 70, 140, 255))
    P(d, [(x-s*.11, y-s*.55), (x+s*.11, y-s*.55), (x+s*.23, y-s*.17), (x-s*.23, y-s*.17)], (110, 160, 220, 255))
    E(d, x, y-s*.69, s*.21, s*.2, (70, 40, 30, 255)); E(d, x, y-s*.65, s*.16, s*.16, (176, 122, 92, 255))
    P(d, [(x-s*.18, y-s*.75), (x+s*.18, y-s*.75), (x, y-s*.87)], (70, 40, 30, 255))
    for k in (-.06, .06): E(d, x+s*k, y-s*.66, s*.022, s*.028, DARK)
    d.line((x-s*.04, y-s*.57, x+s*.04, y-s*.57), fill=DARK, width=max(2, int(s*.015)))
    if racket:
        d.line((x+s*.12, y-s*.45, x+s*.36, y-s*.72), fill=GOLD, width=int(s*.04))
        d.ellipse((x+s*.3, y-s*1.02, x+s*.54, y-s*.68), outline=GOLD, width=int(s*.035))
        for i in range(1, 4): d.line((x+s*(.3+i*.06), y-s*.98, x+s*(.3+i*.06), y-s*.72), fill=WHITE, width=2)

def room(W, H):
    img = gradient(W, H, [(0, (70, 34, 52)), (1, (40, 20, 32))]); d = ImageDraw.Draw(img)
    for x in range(0, W, max(40, W//18)): R(d, x, 0, x+W//50, H*.8, (80, 40, 60, 255))
    R(d, 0, H*.8, W, H, (104, 66, 46, 255))
    return img, d

def fireplace(d, W, H, u, cx):
    R(d, cx-u*.3, H*.3, cx+u*.3, H*.8, BRICK)
    for i, y in enumerate(np.arange(H*.3, H*.8, u*.045)):
        d.line((cx-u*.3, y, cx+u*.3, y), fill=(90, 40, 36, 255), width=3)
        for x in np.arange(cx-u*.3+(i % 2)*u*.05, cx+u*.3, u*.1): d.line((x, y, x, y+u*.045), fill=(90, 40, 36, 255), width=3)
    R(d, cx-u*.34, H*.3, cx+u*.34, H*.33, WHITE); R(d, cx-u*.19, H*.48, cx+u*.19, H*.8, (14, 8, 10, 255))
    for k, c in ((-.24, RED), (.24, GREEN)):
        R(d, cx+u*k-u*.025, H*.33, cx+u*k+u*.025, H*.42, c); E(d, cx+u*k+u*.018, H*.42, u*.04, u*.024, c)

def boots(d, x, top, u):
    for k in (-.08, .08):
        R(d, x+u*k-u*.055, top, x+u*k+u*.055, top+u*.1, RED); R(d, x+u*k-u*.058, top+u*.09, x+u*k+u*.058, top+u*.12, WHITE)
        R(d, x+u*k-u*.048, top+u*.12, x+u*k+u*.048, top+u*.2, DARK); E(d, x+u*k*1.35, top+u*.2, u*.075, u*.038, DARK)

def tree(img, x, base, s):
    d = ImageDraw.Draw(img); R(d, x-s*.05, base-s*.12, x+s*.05, base, (96, 62, 40, 255))
    for i in range(3):
        y = base-s*(.1+i*.24); w = s*(.38-i*.09); P(d, [(x-w, y), (x+w, y), (x, y-s*.38)], (30, 100-i*4, 62, 255))
    rng = random.Random(8)
    for _ in range(34):
        t = rng.random(); y = base-s*(.14+t*.7); w = s*.3*(1-t)
        px = x+rng.uniform(-w, w); c = rng.choice([(255, 90, 80), (255, 204, 84), (120, 190, 255)])
        glow(img, px, y, s*.05, c, .7); E(ImageDraw.Draw(img), px, y, s*.015, s*.015, (*c, 255))
    ImageDraw.Draw(img).regular_polygon((x, base-s*.98, s*.07), 5, fill=GOLD)

def build(scene, W, H):
    u = min(W, H); tall = H > W; fx = {}
    if scene in ("roof", "title", "end"):
        img = gradient(W, H, [(0, (12, 20, 56)), (.7, (58, 84, 140)), (1, (130, 160, 200))])
        stars(img, W, H, 300, 2); moon(img, W*.18, H*.16, u*.07); d = ImageDraw.Draw(img)
        P(d, [(0, H*.86), (W*.5, H*.62), (W, H*.86), (W, H), (0, H)], (70, 40, 50, 255))
        d.line((0, H*.86, W*.5, H*.62, W, H*.86), fill=WHITE, width=int(u*.035))
        cx = W*.64
        boots_y = H*.5
        R(d, cx-u*.14, boots_y+u*.06, cx+u*.14, H*.74, BRICK); R(d, cx-u*.16, boots_y+u*.05, cx+u*.16, boots_y+u*.09, WHITE)
        santa(d, cx, boots_y-u*.04, u*.08)
        R(d, cx-u*.14, boots_y+u*.06, cx+u*.14, H*.74, BRICK); R(d, cx-u*.16, boots_y+u*.05, cx+u*.16, boots_y+u*.09, WHITE)
        elf(d, W*.3, H*.775, u*.3); fx["snow"] = 220
    elif scene == "santa":
        img = gradient(W, H, [(0, (60, 28, 24)), (1, (24, 12, 14))]); d = ImageDraw.Draw(img)
        for i, y in enumerate(np.arange(0, H, u*.07)):
            d.line((0, y, W, y), fill=(96, 46, 40, 255), width=4)
            for x in np.arange((i % 2)*u*.08, W, u*.16): d.line((x, y, x, y+u*.07), fill=(96, 46, 40, 255), width=4)
        santa(d, W*.5, H*.46, u*.22)
        R(d, 0, 0, W*.5-u*.34, H, DARK); R(d, W*.5+u*.34, 0, W, H, DARK); fx["snow"] = 25
    elif scene in ("elf", "outside"):
        img = gradient(W, H, [(0, (16, 30, 70)), (1, (90, 124, 180))]); stars(img, W, H, 250, 6); d = ImageDraw.Draw(img)
        E(d, W*.5, H*1.08, W*.9, H*.3, WHITE)
        elf(d, W*.5, H*.8, u*.62); fx["snow"] = 200
    elif scene in ("boots", "girl", "butter"):
        img, d = room(W, H); cx = W*(.5 if tall else .6)
        fireplace(d, W, H, u, cx); boots(d, cx, H*.48, u)
        girl(d, cx-u*(.26 if tall else .46), H*.9, u*.34, racket=scene != "butter")
        if scene == "butter":
            bx, by = cx-u*.02, H*.76
            R(d, bx-u*.09, by, bx+u*.09, by+u*.07, GOLD); R(d, bx-u*.04, by, bx+u*.03, by+u*.07, (240, 240, 236, 255))
            d.text((bx, by-u*.04), "BUTTER", font=font(int(u*.045)), anchor="mm", fill=GOLD, stroke_width=3, stroke_fill=DARK)
        glow(img, cx, H*.3, u*.6, AMBER, .22)
    elif scene == "crash":
        img, d = room(W, H); tree(img, W*.62, H*.85, u*.7); d = ImageDraw.Draw(img)
        santa(d, W*.32, H*.64, u*.11); boots(d, W*.32+u*.2, H*.62, u)
        ax, ay = W*.36, H*.38
        P(d, [(ax, ay+u*.1), (ax-u*.07, ay-u*.04), (ax+u*.07, ay-u*.04)], WHITE); E(d, ax, ay-u*.07, u*.035, u*.035, SKIN)
        d.ellipse((ax-u*.05, ay-u*.15, ax+u*.05, ay-u*.12), outline=GOLD, width=5)
        for k in (-1, 1):
            d.line((ax+k*u*.13, ay-u*.18, ax+k*u*.13, ay-u*.04), fill=WHITE, width=5)
    elif scene in ("morning", "note"):
        img, d = room(W, H)
        if scene == "morning":
            tree(img, W*.5, H*.84, u*.8); d = ImageDraw.Draw(img)
            for k, c in ((.26, RED), (.74, GREEN), (.64, (110, 90, 190, 255))):
                R(d, W*k-u*.08, H*.76, W*k+u*.08, H*.86, c); R(d, W*k-u*.012, H*.76, W*k+u*.012, H*.86, GOLD)
            fx["dust"] = 80
        else:
            glow(img, W*.5, H*.45, u*.9, AMBER, .35); d = ImageDraw.Draw(img)
            pw, ph = u*.86, u*.62; x0, y0 = W*.5-pw/2, H*.46-ph/2
            R(d, x0, y0, x0+pw, y0+ph, (248, 240, 214, 255))
            for i, line in enumerate(['Regarding "we\'ll see."', "Our representative", "will be in touch.", "- N."]):
                d.text((W*.5, y0+ph*(.2+i*.2)), line, font=font(int(u*.062), "BoldItalic"), anchor="mm", fill=DARK)
    else:
        raise ValueError(scene)
    return img, fx

def score(voice):
    """Bouncy sleigh-bell bed: oom-pah bass, plucked melody, jingles."""
    n = len(voice); bed = np.zeros(n); rng = np.random.default_rng(3); beat = 60/112
    def add(t, sig):
        i = int(t*render.SR); m = min(len(sig), n-i)
        if m > 0: bed[i:i+m] += sig[:m]
    def pluck(f, dur=.5, decay=8):
        t = np.arange(int(dur*render.SR))/render.SR
        return (np.sin(2*np.pi*f*t)+.3*np.sin(4*np.pi*f*t))*np.exp(-t*decay)*np.minimum(1, t*200)
    roots = [130.8, 174.6, 196, 130.8]; penta = [523.3, 587.3, 659.3, 784, 880, 1046.5]
    for b in range(int(n/render.SR/beat)):
        r = roots[(b//8) % 4]
        add(b*beat, pluck(r*(1 if b % 2 == 0 else 1.5), .5, 7)*.7)
        if b % 4 != 3: add((b+.5)*beat, pluck(rng.choice(penta), .6, 9)*.22)
        j = rng.standard_normal(int(.09*render.SR)); j = np.diff(j, prepend=0)*np.exp(-np.arange(len(j))/(.018*render.SR))
        add(b*beat, j*.16)
    env = np.convolve(np.abs(voice), np.ones(6000)/6000, "same")
    t = np.arange(n)/render.SR
    mix = voice + bed*.11*(1-.55*np.clip(env/.04, 0, 1))*np.minimum(1, (n/render.SR-t)/2)
    return mix/max(1, np.abs(mix).max()/.97)

LONG = [
 ("roof", "At eleven fifty two on Christmas Eve, Santa Claus got stuck in a chimney in Ohio."),
 ("santa", "This was not, he wished to make clear, a weight issue. It was a chimney issue. The chimney had been built in 1974 by a man named Gary, and Gary had cut corners."),
 ("title", "This is what happened next."),
 ("santa", "Pull, said Santa."),
 ("elf", "I'm not authorized to pull, said Nutmeg."),
 ("elf", "Nutmeg was an elf, third class, four hundred years old and recently elected union representative. She had a clipboard, and had been waiting all year to use it."),
 ("elf", "Pulling is Extraction, she said. Extraction is a reindeer duty."),
 ("santa", "The reindeer don't have hands."),
 ("elf", "Then you can see why nothing's been extracted since 1823."),
 ("santa", "Santa breathed out, which helped, and then in, which didn't. What do you want?"),
 ("outside", "Nutmeg flipped a page. Dental."),
 ("santa", "You live on candy canes."),
 ("outside", "Yes. Hence."),
 ("boots", "Down below, a seven year old named Priya walked into the living room holding a tennis racket. She looked up the flue at two large black boots."),
 ("girl", "Are you a burglar?"),
 ("boots", "Ho ho ho, said Santa."),
 ("girl", "That's exactly what a burglar would say if he'd done research."),
 ("boots", "I'm Santa."),
 ("girl", "Prove it. What did I ask for?"),
 ("santa", "Santa closed his eyes. He had two billion children in the system, and the system was an elf named Kevin. A... bike?"),
 ("girl", "Priya raised the racket."),
 ("elf", "A microscope! hissed Nutmeg down the chimney. And for her parents to stop saying, we'll see."),
 ("girl", "Priya lowered the racket. Okay. The first one's doable. The second one's ambitious."),
 ("santa", "We don't do the second one, said Santa. Nobody can do the second one."),
 ("butter", "Priya thought about it. Then she fetched the butter."),
 ("butter", "It took one full stick, two tugs from a child who was not bound by any labor agreement, and a noise Santa would later describe as, dignified."),
 ("crash", "He shot out of the fireplace, crossed the rug on his back and came to rest against the tree, where an angel fell off the top and landed on him, point first."),
 ("elf", "Nutmeg climbed down after him, wrote, unsafe working conditions, and underlined it twice."),
 ("morning", "Santa set the microscope under the tree. He ate one cookie. He looked at the butter on his coat, and then he ate a second cookie, because it had been that kind of night."),
 ("santa", "Fine, he said at the chimney. Dental."),
 ("elf", "And vision."),
 ("santa", "Don't push it."),
 ("elf", "I'm not authorized to push it, said Nutmeg. That's also a reindeer duty."),
 ("morning", "On Christmas morning, Priya's parents found a microscope, a greasy angel, and a note in very small handwriting."),
 ("note", "It said, regarding, we'll see. Our representative will be in touch."),
 ("end", "On December twenty sixth, she was."),
]

SHORT = [
 ("roof", "Santa is stuck in a chimney, and his elf refuses to help."),
 ("elf", "I'm not authorized to pull, she said. Pulling is a reindeer duty."),
 ("santa", "The reindeer don't have hands."),
 ("elf", "Then you can see why nothing's been pulled since 1823."),
 ("santa", "What do you want?"),
 ("outside", "Dental."),
 ("santa", "You live on candy canes."),
 ("outside", "Yes. Hence."),
 ("girl", "Then a seven year old walks in with a tennis racket."),
 ("butter", "And she goes to get the butter."),
 ("end", "Full story on the channel."),
]

CARDS = {"title": ("THE ELF WHO UNIONIZED", "the chimney"), "end": ("MERRY CHRISTMAS", "Would you give Nutmeg dental?")}

def thumb():
    for name, W, H in (("xmas_thumbnail", 1280, 720),):
        im = render.frame("roof", 0, 20, 4, W, H, None, None).convert("RGBA"); d = ImageDraw.Draw(im)
        for i, (text, c) in enumerate((("SANTA'S", (255, 255, 255)), ("STUCK.", AMBER))):
            d.text((50, 100+i*120), text, font=font(112), anchor="lm", fill=c, stroke_width=9, stroke_fill=(0, 0, 0))
        im.convert("RGB").save(f"{render.OUT}/{name}.jpg", quality=92)

render.build, render.score, render.SPEED = build, score, 1.02

if __name__ == "__main__":
    os.makedirs(render.OUT, exist_ok=True)
    if sys.argv[1] == "--preview":
        names = "roof santa elf outside boots girl butter crash morning note".split()
        sheet = Image.new("RGB", (480*5, 270*2+480*2))
        for i, n in enumerate(names):
            sheet.paste(render.frame(n, 0, 10, 3, 1920, 1080, None, None).resize((480, 270)), (i % 5*480, i//5*270))
            sheet.paste(render.frame(n, 0, 10, 3, 1080, 1920, "I'm not authorized to pull.", None).resize((270, 480)), (i % 5*480+105, 540+i//5*480))
        sheet.save(f"{sys.argv[2]}/xmas.jpg"); sys.exit()
    from kokoro_onnx import Kokoro
    m = sys.argv[2-1]
    k = Kokoro(f"{m}/kokoro-v1.0.onnx", f"{m}/voices-v1.0.bin")
    thumb(); render.CACHE.clear()
    with Pool(os.cpu_count()) as pool:
        render.render(k, "xmas_short", SHORT, 1080, 1920, pool, {"end": CARDS["end"]})
        render.render(k, "xmas_full", LONG, 1920, 1080, pool, CARDS)
