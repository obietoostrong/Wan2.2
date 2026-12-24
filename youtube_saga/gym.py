"""'The Old Man on Bench Three'. Usage: gym.py MODEL_DIR  (or gym.py --preview DIR)"""
import os, sys
from multiprocessing import Pool
import numpy as np
from PIL import Image, ImageDraw
import render
from art import gradient, glow, font, AMBER, INK

STEEL, PAD = (150, 156, 170, 255), (130, 40, 44, 255)

def barbell(d, x, y, w, u, plates=False):
    d.line((x-w/2, y, x+w/2, y), fill=STEEL, width=int(u*.014))
    for k in (-1, 1):
        d.rectangle((x+k*w*.42-u*.006, y-u*.025, x+k*w*.42+u*.006, y+u*.025), fill=STEEL)
        if plates: d.rounded_rectangle((x+k*w*.47-u*.018, y-u*.08, x+k*w*.47+u*.018, y+u*.08), u*.01, fill=INK)

def limb(d, pts, w): 
    d.line(pts, fill=INK, width=int(w), joint="curve")
    for x, y in (pts[0], pts[-1]): d.ellipse((x-w/2, y-w/2, x+w/2, y+w/2), fill=INK)

def athlete(d, x, floor, s, old=False, arms=True):
    """Standing figure in shorts and tee, height s."""
    for k in (-1, 1):
        limb(d, [(x+k*s*.06, floor-s*.45), (x+k*s*.1, floor)], s*.085)
        if arms: limb(d, [(x+k*s*.11, floor-s*.73), (x+k*s*.19, floor-s*.56), (x+k*s*.18, floor-s*.42)], s*.055)
    d.polygon([(x-s*.14, floor-s*.77), (x+s*.14, floor-s*.77), (x+s*.09, floor-s*.42), (x-s*.09, floor-s*.42)], fill=INK)
    d.ellipse((x-s*.085, floor-s*.97, x+s*.085, floor-s*.8), fill=INK)
    if old: d.arc((x-s*.087, floor-s*.975, x+s*.087, floor-s*.8), 190, 350, fill=(215, 215, 222, 255), width=max(2, int(s*.025)))

def seated(d, x, floor, u):
    """Old man sitting on the bench, bar across his lap."""
    seat = floor-u*.17
    limb(d, [(x, seat-u*.02), (x+u*.15, seat), (x+u*.16, floor)], u*.06)
    limb(d, [(x, seat-u*.02), (x+u*.04, seat-u*.22)], u*.11)
    d.ellipse((x+u*.015, seat-u*.37, x+u*.135, seat-u*.25), fill=INK)
    d.arc((x+u*.015, seat-u*.375, x+u*.135, seat-u*.255), 180, 330, fill=(215, 215, 222, 255), width=int(u*.014))
    limb(d, [(x+u*.04, seat-u*.2), (x+u*.07, seat-u*.09), (x+u*.15, seat-u*.07)], u*.04)

def bench(d, x, floor, u):
    d.rounded_rectangle((x-u*.22, floor-u*.17, x+u*.14, floor-u*.13), u*.015, fill=PAD)
    for k in (-.18, .09): d.rectangle((x+u*k, floor-u*.13, x+u*k+u*.025, floor), fill=INK)
    d.text((x-u*.04, floor-u*.075), "3", font=font(int(u*.07)), anchor="mm", fill=AMBER)

def build(scene, W, H):
    u = min(W, H)
    img = gradient(W, H, [(0, (26, 28, 48)), (.75, (70, 52, 66)), (1, (34, 26, 32))]); d = ImageDraw.Draw(img)
    floor = H*.69
    x0, x1, y0, y1 = W*.1, W*.9, H*.14, H*.47
    sky = gradient(int(x1-x0), int(y1-y0), [(0, (70, 80, 130)), (.6, (240, 150, 100)), (1, (255, 214, 140))])
    img.paste(sky, (int(x0), int(y0)))
    glow(img, W*.5, y1-u*.02, u*.3, (255, 220, 150), .9); d = ImageDraw.Draw(img)
    for k in range(4):
        x = x0+(x1-x0)*k/3; d.rectangle((x-u*.012, y0, x+u*.012, y1), fill=INK)
    for y in (y0, y1): d.rectangle((x0-u*.012, y-u*.012, x1+u*.012, y+u*.012), fill=INK)
    d.rectangle((0, floor, W, H), fill=(30, 24, 30, 255))
    cx = W*.5
    if scene in ("bench", "end"):
        bench(d, cx, floor, u); seated(d, cx-u*.05, floor, u); barbell(d, cx+u*.1, floor-u*.245, u*.6, u)
    elif scene == "kid":
        bench(d, W*.36, floor, u); seated(d, W*.31, floor, u); barbell(d, W*.46, floor-u*.245, u*.45, u)
        athlete(d, W*.78, floor+u*.02, u*.46)
        d.text((W*.78, floor-u*.52), "HA!", font=font(int(u*.075)), anchor="mm", fill=(255, 255, 255, 255))
    elif scene == "grandson":
        athlete(d, cx, floor+u*.03, u*.5, old=True, arms=False)
        limb(d, [(cx-u*.04, floor-u*.33), (cx-u*.1, floor-u*.45), (cx-u*.07, floor-u*.56)], u*.035)
        limb(d, [(cx+u*.04, floor-u*.33), (cx+u*.1, floor-u*.45), (cx+u*.07, floor-u*.56)], u*.035)
        athlete(d, cx, floor-u*.48, u*.2, arms=False)
        for k in (-1, 1): limb(d, [(cx+k*u*.015, floor-u*.61), (cx+k*u*.12, floor-u*.68)], u*.025)
    elif scene == "rack":
        for k in (-.34, .34):
            d.rectangle((cx+u*k-u*.015, floor-u*.55, cx+u*k+u*.015, floor), fill=INK)
        barbell(d, cx, floor-u*.46, u*.86, u, plates=True)
        athlete(d, cx, floor+u*.02, u*.48, old=True)
    elif scene != "empty":
        raise ValueError(scene)
    return img, {"dust": 90}

def score(voice):
    """Warm piano-like arpeggio that lifts toward the end."""
    n = len(voice); bed = np.zeros(n); SR = render.SR; step = 60/88/2
    chords = [(130.8, 261.6, 329.6, 392), (110, 220, 261.6, 329.6), (87.3, 174.6, 261.6, 349.2), (98, 196, 293.7, 392)]
    def add(t, f, amp):
        i = int(t*SR); tt = np.arange(int(1.6*SR))/SR; m = min(len(tt), n-i)
        if m > 0: bed[i:i+m] += amp*((np.sin(2*np.pi*f*tt)+.4*np.sin(4*np.pi*f*tt)*np.exp(-tt*4))*np.exp(-tt*2.6)*np.minimum(1, tt*150))[:m]
    for b in range(int(n/SR/step)):
        c = chords[(b//8) % 4]
        if b % 8 == 0: add(b*step, c[0]/2, 1.2)
        add(b*step, c[[1, 2, 3, 2][b % 4]], .6 + .5*b*step*SR/n)
    env = np.convolve(np.abs(voice), np.ones(6000)/6000, "same"); t = np.arange(n)/SR
    mix = voice + bed*.07*(1-.5*np.clip(env/.04, 0, 1))*np.minimum(1, (n/SR-t)/2)
    return mix/max(1, np.abs(mix).max()/.97)

STORY = [
 ("bench", "Every morning at six, an old man sat on bench three and lifted nothing but the bar."),
 ("kid", "A kid laughed, and asked why he bothered."),
 ("grandson", "Last spring, said the man, I couldn't lift my grandson."),
 ("rack", "He racked the bar."),
 ("grandson", "He's gotten heavier. So have I."),
 ("end", "Show up today."),
]

render.build, render.score, render.SPEED = build, score, .94

if __name__ == "__main__":
    os.makedirs(render.OUT, exist_ok=True)
    if sys.argv[1] == "--preview":
        names = "bench kid grandson rack".split()
        sheet = Image.new("RGB", (540*4, 960))
        for i, s in enumerate(names):
            sheet.paste(render.frame(s, 0, 10, 3, 1080, 1920, "He's gotten heavier. So have I.", None).resize((540, 960)), (i*540, 0))
        sheet.save(f"{sys.argv[2]}/gym.jpg"); sys.exit()
    from kokoro_onnx import Kokoro
    m = sys.argv[1]
    k = Kokoro(f"{m}/kokoro-v1.0.onnx", f"{m}/voices-v1.0.bin")
    with Pool(os.cpu_count()) as pool:
        render.render(k, "gym_bench_three", STORY, 1080, 1920, pool, {"end": ("SHOW UP", "one rep at a time")})
