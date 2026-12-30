"""'Biscuit: A Thousand Miles Home', 10 vertical parts. Usage: teddy.py MODEL_DIR  (or --preview DIR)"""
import math, os, random, subprocess, sys, wave
from multiprocessing import Pool
import numpy as np
from PIL import Image, ImageDraw
import render
from art import gradient, glow, stars, moon, font, ridge, house, AMBER

W, H, U = 0, 0, 1080
FUR, FUR2, DARK, RED = (166, 112, 68, 255), (214, 172, 120, 255), (28, 18, 16, 255), (200, 52, 56, 255)
WHITE, SKIN, GOLD = (244, 240, 232, 255), (222, 168, 138, 255), (255, 204, 84, 255)

def E(d, x, y, rx, ry, c): d.ellipse((x-rx, y-ry, x+rx, y+ry), fill=c)
def R(d, a, b, c, e, f): d.rectangle((a, b, c, e), fill=f)

def bear(d, x, y, s, eyes="both", tag=True):
    """Feet at (x, y), height s. eyes: both, one, patched."""
    for k in (-1, 1):
        E(d, x+k*s*.19, y-s*.09, s*.14, s*.11, FUR); E(d, x+k*s*.2, y-s*.07, s*.08, s*.06, FUR2)
        E(d, x+k*s*.28, y-s*.36, s*.09, s*.16, FUR)
        E(d, x+k*s*.23, y-s*.93, s*.13, s*.13, FUR); E(d, x+k*s*.23, y-s*.93, s*.07, s*.07, FUR2)
    E(d, x, y-s*.3, s*.27, s*.25, FUR); E(d, x, y-s*.27, s*.16, s*.16, FUR2)
    E(d, x, y-s*.68, s*.31, s*.28, FUR); E(d, x, y-s*.6, s*.15, s*.12, FUR2)
    E(d, x, y-s*.65, s*.055, s*.038, DARK)
    d.arc((x-s*.07, y-s*.63, x+s*.07, y-s*.54), 20, 160, fill=DARK, width=max(2, int(s*.014)))
    for k in (-1, 1):
        ex, ey = x+k*s*.12, y-s*.74
        if k == 1 and eyes == "one":
            for a in (-1, 1): d.line((ex-s*.035, ey-a*s*.035, ex+s*.035, ey+a*s*.035), fill=DARK, width=max(2, int(s*.014)))
        else:
            c = (70, 150, 220, 255) if (k == 1 and eyes == "patched") else DARK
            E(d, ex, ey, s*.048, s*.048, c); E(d, ex-s*.014, ey-s*.016, s*.013, s*.013, WHITE)
    d.polygon([(x, y-s*.44), (x-s*.13, y-s*.5), (x-s*.13, y-s*.37)], fill=RED)
    d.polygon([(x, y-s*.44), (x+s*.13, y-s*.5), (x+s*.13, y-s*.37)], fill=RED); E(d, x, y-s*.44, s*.035, s*.035, RED)
    if tag:
        R(d, x+s*.3, y-s*.27, x+s*.46, y-s*.16, WHITE); d.line((x+s*.29, y-s*.34, x+s*.34, y-s*.27), fill=WHITE, width=3)
        for i in (0, 1): R(d, x+s*.32, y-s*(.245-i*.04), x+s*.44, y-s*(.235-i*.04), DARK)

def girl(d, x, y, s):
    for k in (-.08, .08): R(d, x+s*k-s*.03, y-s*.22, x+s*k+s*.03, y, SKIN); E(d, x+s*k, y, s*.07, s*.035, (90, 70, 140, 255))
    d.polygon([(x-s*.12, y-s*.56), (x+s*.12, y-s*.56), (x+s*.24, y-s*.18), (x-s*.24, y-s*.18)], fill=(236, 190, 70, 255))
    for k in (-1, 1): E(d, x+k*s*.2, y-s*.66, s*.08, s*.11, (84, 48, 30, 255))
    E(d, x, y-s*.69, s*.2, s*.19, (84, 48, 30, 255)); E(d, x, y-s*.65, s*.16, s*.16, SKIN)
    for k in (-.06, .06): E(d, x+s*k, y-s*.66, s*.022, s*.03, DARK)
    d.arc((x-s*.06, y-s*.64, x+s*.06, y-s*.55), 20, 160, fill=DARK, width=max(2, int(s*.015)))

def sky(stops): return gradient(W, H, stops)
NIGHT = [(0, (10, 16, 44)), (.7, (52, 76, 130)), (1, (24, 30, 50))]
DAWN = [(0, (60, 90, 150)), (.55, (240, 160, 120)), (.72, (255, 210, 150)), (1, (90, 70, 66))]
DAY = [(0, (90, 160, 225)), (.7, (196, 226, 244)), (1, (120, 150, 110))]
GREY = [(0, (50, 60, 78)), (.7, (116, 128, 146)), (1, (40, 44, 54))]
FY = .62   # ground line

def road(img, d, col=(52, 50, 62, 255)):
    R(d, 0, H*FY, W, H, (50, 70, 52, 255)); d.polygon([(W*.46, H*FY), (W*.54, H*FY), (W*1.15, H), (-W*.15, H)], fill=col)
    for i in range(5):
        y = H*(FY+.015+i*i*.012+i*.012); R(d, W*.5-4-i*3, y, W*.5+4+i*3, y+14+i*12, GOLD)

def build(key):
    scene, part, eyes = key.split(":")
    fx = {"dust": 40}; y = H*(FY+.1); s = U*.46
    tag = int(part) < 8
    if scene in ("unit", "door"):
        img = sky([(0, (34, 34, 44)), (1, (16, 16, 22))]); d = ImageDraw.Draw(img)
        R(d, W*.08, H*.2, W*.92, H*FY, (78, 84, 100, 255))
        for i in range(16): R(d, W*.08, H*(.2+i*.0325), W*.92, H*(.2+i*.0325)+6, (58, 62, 76, 255))
        if scene == "door":
            R(d, W*.08, H*.54, W*.92, H*FY, (255, 214, 140, 255)); glow(img, W*.5, H*.66, U*.7, AMBER, .6); d = ImageDraw.Draw(img)
        d.text((W*.5, H*.37), "UNIT 14", font=font(96), anchor="mm", fill=WHITE, stroke_width=4, stroke_fill=DARK)
        R(d, 0, H*FY, W, H, (44, 40, 46, 255))
        for bx, by, bw in ((.06, .64, .24), (.74, .6, .22)):
            R(d, W*bx, H*by-200, W*(bx+bw), H*by+40, (150, 110, 72, 255)); R(d, W*bx, H*by-120, W*(bx+bw), H*by-92, (196, 160, 110, 255))
        bear(d, W*.5, y, s, eyes, tag)
        if scene == "unit":
            R(d, W*.26, y-U*.14, W*.74, y+U*.06, (170, 128, 84, 255))
            d.text((W*.5, y-U*.04), "JUNIE'S THINGS", font=font(48), anchor="mm", fill=DARK)
    elif scene in ("road", "rain", "dawn"):
        img = sky({"road": DAY, "rain": GREY, "dawn": DAWN}[scene]); d = ImageDraw.Draw(img)
        ridge(d, W, H, H*.66, U*.03, (70, 80, 110, 255), int(part)); road(img, d); bear(d, W*.42, y+U*.05, s, eyes, tag)
        if scene == "rain": fx["rain"] = 260
    elif scene == "truck":
        img = sky(NIGHT); stars(img, W, H, 300, int(part)); moon(img, W*.8, H*.16, 70); d = ImageDraw.Draw(img)
        ridge(d, W, H, H*.66, U*.02, (26, 34, 60, 255), 5); road(img, d)
        bx, by = W*.45, H*.66
        bear(d, bx, by-U*.05, U*.34, eyes, tag)
        R(d, W*.1, by-U*.12, W*.72, by+U*.08, RED); R(d, W*.72, by-U*.34, W*.93, by+U*.08, RED)
        R(d, W*.76, by-U*.29, W*.89, by-U*.15, (170, 210, 240, 255))
        for k in (.24, .8): E(d, W*k, by+U*.09, U*.09, U*.09, DARK); E(d, W*k, by+U*.09, U*.035, U*.035, (150, 150, 160, 255))
        d.text((W*.5, H*.37), "WEST  →" if part == "3" else "EAST  →", font=font(70), anchor="mm", fill=WHITE, stroke_width=5, stroke_fill=DARK)
    elif scene == "dog":
        img = sky(DAY); d = ImageDraw.Draw(img); ridge(d, W, H, H*.66, U*.03, (90, 130, 96, 255), 9); R(d, 0, H*FY, W, H, (96, 128, 80, 255))
        x, c = W*.66, (112, 106, 112, 255)
        E(d, x+U*.04, y-U*.2, U*.2, U*.13, c)
        for k in (-.1, .0, .1, .18): R(d, x+U*k-18, y-U*.16, x+U*k+18, y, c)
        E(d, x-U*.14, y-U*.36, U*.13, U*.12, c); E(d, x-U*.24, y-U*.33, U*.08, U*.055, c); E(d, x-U*.3, y-U*.34, 22, 18, DARK)
        for k in (-.21, -.06): E(d, x+U*k, y-U*.44, U*.045, U*.09, (70, 64, 72, 255))
        E(d, x-U*.17, y-U*.39, 13, 13, DARK); d.line((x+U*.22, y-U*.24, x+U*.32, y-U*.38), fill=c, width=34)
        bear(d, W*.25, y, U*.36, eyes, tag)
    elif scene == "river":
        img = sky(GREY if eyes == "one" else DAY); d = ImageDraw.Draw(img); ridge(d, W, H, H*.55, U*.03, (70, 100, 90, 255), 11)
        R(d, 0, H*.55, W, H, (40, 100, 140, 255)); fx["water"] = (H*.55, 1)
        bear(d, W*.5, H*.69, U*.38, eyes, tag)
        d.polygon([(W*.24, H*.67), (W*.76, H*.67), (W*.66, H*.74), (W*.34, H*.74)], fill=(176, 122, 74, 255))
    elif scene == "diner":
        img = sky([(0, (120, 60, 56)), (1, (50, 26, 30))]); d = ImageDraw.Draw(img)
        R(d, W*.08, H*.16, W*.92, H*.44, (150, 190, 220, 255)); R(d, W*.49, H*.16, W*.51, H*.44, DARK)
        d.text((W*.5, H*.385), "DOT'S DINER", font=font(80), anchor="mm", fill=RED, stroke_width=4, stroke_fill=WHITE)
        dx, dy = W*.72, H*.5
        E(d, dx, dy+U*.22, U*.18, U*.2, (90, 160, 150, 255)); E(d, dx, dy, U*.11, U*.12, SKIN)
        E(d, dx, dy-U*.09, U*.12, U*.07, (210, 210, 218, 255)); E(d, dx, dy-U*.16, U*.05, U*.045, (210, 210, 218, 255))
        for k in (-.04, .04): d.ellipse((dx+U*k-30, dy-28, dx+U*k+30, dy+24), outline=DARK, width=6)
        d.arc((dx-40, dy+20, dx+40, dy+70), 20, 160, fill=DARK, width=6)
        R(d, 0, H*.66, W, H*.69, (196, 160, 120, 255)); R(d, 0, H*.69, W, H, (110, 70, 52, 255))
        bear(d, W*.33, H*.67, U*.42, eyes, tag)
        d.line((W*.46, H*.45, W*.55, H*.55), fill=(220, 224, 232, 255), width=8)
        d.line((W*.55, H*.55, W*.62, H*.58), fill=(70, 150, 220, 255), width=4)
        glow(img, W*.5, H*.5, U*.7, AMBER, .18)
    elif scene == "snow":
        img = sky(NIGHT); stars(img, W, H, 150, 8); d = ImageDraw.Draw(img); ridge(d, W, H, H*.66, U*.03, (130, 150, 190, 255), 13)
        R(d, 0, H*FY, W, H, (226, 232, 244, 255)); bear(d, W*.5, y+U*.04, s, eyes, int(part) < 8)
        E(d, W*.5, y+U*.06, U*.34, U*.09, (238, 242, 250, 255)); fx["snow"] = 260
        if part == "8": R(d, W*.76, H*.45, W*.88, H*.49, WHITE)
    elif scene in ("town", "poster"):
        img = sky(DAWN if scene == "poster" else NIGHT); stars(img, W, H, 150, 4); d = ImageDraw.Draw(img)
        rng = random.Random(3)
        for row, base, col in ((0, H*.6, (50, 56, 90, 255)), (1, H*FY, (34, 34, 56, 255))):
            x = -40
            while x < W:
                bw = rng.uniform(150, 210); house(d, x, base, bw, rng.uniform(150, 230), col, lit=rng.random() < .5); x += bw*1.25
        R(d, 0, H*FY, W, H, (40, 38, 50, 255))
        if scene == "poster":
            R(d, W*.55, H*.3, W*.6, H*.86, (96, 66, 44, 255)); R(d, W*.3, H*.33, W*.86, H*.66, (250, 244, 220, 255))
            d.text((W*.58, H*.36), "LOST BEAR", font=font(66), anchor="mm", fill=RED)
            bear(d, W*.58, H*.585, U*.27, "both", False)
            d.text((W*.58, H*.625), "his name is Biscuit", font=font(38, "Italic"), anchor="mm", fill=DARK)
            bear(d, W*.19, H*.73, U*.3, eyes, False)
        else: bear(d, W*.5, y+U*.04, U*.34, eyes, False)
    elif scene in ("window", "porch", "hug"):
        img = sky(NIGHT); stars(img, W, H, 300, 6); d = ImageDraw.Draw(img)
        R(d, W*.1, H*.2, W*.9, H*FY, (130, 76, 70, 255)); d.polygon([(W*.04, H*.2), (W*.5, H*.07), (W*.96, H*.2)], fill=(70, 40, 46, 255))
        if scene == "window":
            R(d, W*.24, H*.3, W*.76, H*.58, (255, 210, 130, 255)); girl(d, W*.5, H*.6, U*.5)
            R(d, W*.49, H*.3, W*.51, H*.34, DARK); R(d, W*.24, H*.58, W*.76, H*.6, WHITE)
            d.regular_polygon((W*.33, H*.34, 46), 5, fill=GOLD)
        else:
            R(d, W*.32, H*.34, W*.68, H*FY, (255, 214, 140, 255)); glow(img, W*.5, H*.55, U*.6, AMBER, .45); d = ImageDraw.Draw(img)
        R(d, 0, H*FY, W, H, (86, 62, 48, 255))
        if scene == "porch": bear(d, W*.5, H*.72, U*.4, eyes, False)
        if scene == "hug": girl(d, W*.5, H*.74, U*.62); bear(d, W*.5, H*.71, U*.25, eyes, False)
        fx["snow"] = 80
    else:
        raise ValueError(scene)
    d = ImageDraw.Draw(img)
    d.text((W*.5, H*.115), f"PART {part}", font=font(74), anchor="mm", fill=GOLD, stroke_width=7, stroke_fill=DARK)
    return img, fx

# (scene, eyes, line)
PARTS = [
 ("Left Behind", [("unit","both","A teddy bear woke up inside a box, inside a locked storage unit."),
   ("unit","both","His name was Biscuit. The box said, Junie's things. It was supposed to go on the moving truck."),
   ("unit","both","It didn't. Junie was now one thousand miles away."),
   ("door","both","Then, for the first time in months, the door began to open.")]),
 ("The Auction", [("door","both","A man with a clipboard said, everything in here gets thrown out Friday."),
   ("door","both","Biscuit held very still. It is what bears are good at."),
   ("door","both","The man turned around. Biscuit ran, which for a bear is mostly falling forward."),
   ("road","both","One thousand miles to go. He took the first step.")]),
 ("The Wrong Truck", [("road","both","Biscuit had short legs and a very long road."),
   ("rain","both","It rained. A bear who gets wet weighs four times as much, and feels it."),
   ("truck","both","So when a red pickup stopped, he climbed in the back and fell asleep, dreaming of home."),
   ("truck","both","He did not notice the sign. The truck was going west. Junie lived east.")]),
 ("Further Away", [("dawn","both","He woke up one thousand, two hundred miles from Junie."),
   ("dawn","both","For a long time, he just sat by the road."),
   ("dawn","both","Then he remembered what she told him when she was scared of the dark. You only have to be brave for one step."),
   ("road","both","So he was brave for one. And then about two million more.")]),
 ("Moose", [("dog","both","The dog found him on a Tuesday, and decided Biscuit was a snack."),
   ("dog","both","Biscuit looked him in the eye and did not squeak. The dog was impressed."),
   ("dog","both","His name, Biscuit decided, was Moose. Moose had nobody waiting for him."),
   ("road","both","So now there were two of them, walking east.")]),
 ("The River", [("river","both","The bridge was closed, and the river was not."),
   ("river","both","Biscuit found an old wooden crate. Moose swam behind and pushed."),
   ("river","one","Halfway across, a branch caught Biscuit's face, and took one button eye."),
   ("dog","one","He made it to the other side, seeing half as much, and going exactly the same direction.")]),
 ("Dot's Diner", [("diner","one","Dot had run the diner for thirty one years, and had never served a bear."),
   ("diner","one","She did not ask questions. She read the tag, got out her sewing tin, and found one blue button."),
   ("diner","patched","It doesn't match, she said. She'll know you anyway."),
   ("dog","patched","Moose stayed for the bacon, and then stayed for Dot. Biscuit waved until he couldn't see them.")]),
 ("The Snow", [("snow","patched","Three hundred miles left, and the snow came."),
   ("snow","patched","It reached his knees, then his bow tie, then his ears."),
   ("snow","patched","The wind took the tag off his paw, the one with Junie's address."),
   ("snow","patched","He watched it go, and the snow closed over him.")]),
 ("Lost Bear", [("dawn","patched","A snow plough dug him out in the morning, and dropped him at the edge of a town."),
   ("town","patched","Hundreds of houses. No tag. No address. No way to know which door."),
   ("poster","patched","Then he saw it, stapled to a pole. A crayon drawing of a bear."),
   ("poster","patched","Lost bear. His name is Biscuit. She had been looking for him the whole time.")]),
 ("Home", [("window","patched","Every night since the move, Junie had left the porch light on."),
   ("porch","patched","That night, there was a very small knock."),
   ("hug","patched","She looked at the blue eye, and the brown eye, and the bow tie. You're late, she whispered."),
   ("hug","patched","It was far, said Biscuit. But only she could hear it.")]),
]

def score(voice):
    """Original stomp-and-clap walking tune."""
    n = len(voice); SR = render.SR; bed = np.zeros(n); beat = 60/126; rng = np.random.default_rng(5)
    def add(t, sig):
        i = int(t*SR); m = min(len(sig), n-i)
        if m > 0: bed[i:i+m] += sig[:m]
    def tone(f, dur, decay, amp):
        t = np.arange(int(dur*SR))/SR
        return amp*(np.sin(2*np.pi*f*t)+.35*np.sin(4*np.pi*f*t)+.15*np.sin(6*np.pi*f*t))*np.exp(-t*decay)*np.minimum(1, t*200)
    roots = [146.8, 196, 220, 146.8]
    tune = [587, 587, 740, 880, 784, 740, 659, 587, 659, 740, 880, 988, 880, 740, 659, 587]
    kt = np.arange(int(.18*SR))/SR; kick = np.sin(2*np.pi*(90-180*kt)*kt)*np.exp(-kt*24)
    for b in range(int(n/SR/beat)):
        r = roots[(b//4) % 4]
        add(b*beat, kick*1.3); add(b*beat, tone(r/2, .4, 8, .7))
        if b % 2:
            c = np.diff(rng.standard_normal(int(.08*SR)), prepend=0); add(b*beat, c*np.exp(-np.arange(len(c))/(.02*SR))*.3)
        add((b+.5)*beat, tone(r*2, .3, 14, .2)); add((b+.5)*beat, tone(r*2.52, .3, 14, .15))
        add(b*beat, tone(tune[b % 16], .5, 6, .25))
    env = np.convolve(np.abs(voice), np.ones(6000)/6000, "same"); t = np.arange(n)/SR
    mix = voice + bed*.1*(1-.55*np.clip(env/.04, 0, 1))*np.minimum(1, (n/SR-t)/2)
    return mix/max(1, np.abs(mix).max()/.97)

_orig_animate = render.animate
def animate(bg, fx, t, w, h):
    im = _orig_animate(bg, fx, t, w, h)
    if fx.get("rain"):
        d = ImageDraw.Draw(im, "RGBA"); rng = random.Random(4); bw, bh = im.size
        for _ in range(fx["rain"]):
            x = rng.random()*bw; y = (rng.random()*bh + t*1500) % bh
            d.line((x, y, x-9, y+38), fill=(200, 220, 255, 120), width=3)
    return im

def setup():
    global W, H
    def b(key, w, h):
        global W, H
        W, H = w, h
        return build(key)
    render.build, render.score, render.animate, render.SPEED = b, score, animate, 1.0
    render.CAPTION_Y = .785

def beats(i):
    title, rows = PARTS[i]
    out = [(f"{s}:{i+1}:{e}", line) for s, e, line in rows]
    s, e, _ = rows[-1]
    last = "The end." if i == 9 else f"Part {i+2} is next."
    out.append((f"{s}:{i+1}:{e}", last))
    return out

def voice_only(k, name, bt):
    voice, _, _ = render.narrate(k, bt)
    wav = f"{render.OUT}/{name}.v.wav"
    with wave.open(wav, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(render.SR); w.writeframes((voice.clip(-1, 1)*32767).astype(np.int16).tobytes())
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", f"{render.OUT}/{name}.mp4", "-i", wav, "-map", "0:v", "-map", "1:a",
        "-c:v", "copy", "-af", "loudnorm=I=-14:TP=-1.5", "-ar", "48000", "-c:a", "aac", "-shortest", f"{render.OUT}/{name}_voiceonly.mp4"], check=True)
    os.remove(wav)

HOOKS = [("LEFT","BEHIND"),("THROWN OUT","FRIDAY"),("WRONG","TRUCK"),("1,200 MILES","TO GO"),("A NEW","FRIEND"),
         ("HE LOST","AN EYE"),("ONE BLUE","BUTTON"),("THE TAG","IS GONE"),("LOST","BEAR"),("HE'S","HOME")]

def thumbs():
    os.makedirs(f"{render.OUT}/biscuit_thumbs", exist_ok=True)
    sheet = Image.new("RGB", (360*5, 1280))
    for i, (_, rows) in enumerate(PARTS):
        s, e, _ = rows[[3,0,3,0,0,2,2,2,2,2][i]]
        render.CACHE.clear()
        im = render.frame(f"{s}:{i+1}:{e}", 0, 20, 4, 1080, 1920, None, None).convert("RGBA"); d = ImageDraw.Draw(im)
        for text, y, col in ((HOOKS[i][0], 400, (255, 255, 255)), (HOOKS[i][1], 545, AMBER)):
            px = 150
            while d.textlength(text, font=font(px)) > 920: px -= 4
            d.text((540, y), text, font=font(px), anchor="mm", fill=col, stroke_width=11, stroke_fill=(0, 0, 0))
        im.convert("RGB").save(f"{render.OUT}/biscuit_thumbs/part{i+1:02}.jpg", quality=92)
        sheet.paste(im.convert("RGB").resize((360, 640)), ((i % 5)*360, (i//5)*640))
    sheet.save(f"{render.OUT}/biscuit_thumbs/contact_sheet.jpg"); render.CACHE.clear()

setup()
if __name__ == "__main__":
    os.makedirs(render.OUT, exist_ok=True)
    thumbs()
    if sys.argv[1] == "--preview": sys.exit()
    from kokoro_onnx import Kokoro
    k = Kokoro(f"{sys.argv[1]}/kokoro-v1.0.onnx", f"{sys.argv[1]}/voices-v1.0.bin")
    with Pool(os.cpu_count()) as pool:
        for i in range(10):
            name = f"biscuit_part{i+1:02}"
            render.render(k, name, beats(i), 1080, 1920, pool, {})
            voice_only(k, name, beats(i))
