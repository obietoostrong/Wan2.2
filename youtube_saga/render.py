"""Narrate, score, animate and encode. Usage: render.py MODEL_DIR [name ...]"""
import math, os, random, subprocess, sys, wave
from multiprocessing import Pool
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from art import build, font, AMBER
from story import EPISODE_1, SHORTS, SERIES

FPS, SR = 24, 24000
SPEED = .92
CAPTION_Y = .72
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, "output")

def narrate(k, beats):
    """One clip per sentence group, so captions line up with speech."""
    audio, caps, scenes, t = [np.zeros(int(SR*.6))], [], [], .6
    for scene, text in beats:
        start = t
        for chunk in split(text):
            a, sr = k.create(chunk, voice="bm_george", speed=SPEED, lang="en-gb")
            assert sr == SR
            caps.append((t, t+len(a)/SR, chunk))
            gap = .28
            audio += [a, np.zeros(int(SR*gap))]; t += len(a)/SR + gap
        pause = .65; audio.append(np.zeros(int(SR*pause))); t += pause
        if scenes and scenes[-1][0] == scene: scenes[-1][2] = t
        else: scenes.append([scene, 0 if not scenes else start, t])
    audio.append(np.zeros(SR*3)); scenes[-1][2] = t+3
    return np.concatenate(audio), caps, scenes

def split(text, limit=14):
    words, out, cur = text.split(), [], []
    for i, w in enumerate(words):
        cur.append(w)
        left = len(words)-i-1
        if (w[-1] in ".?!" and (len(cur) >= 4 or not left)) or (w[-1] == "," and len(cur) >= 8) or (len(cur) >= limit and left > 3):
            out.append(" ".join(cur)); cur = []
    if cur: out.append(" ".join(cur))
    return out

def score(voice):
    """Synthesized drone, slow surf and sparse bells, ducked under the voice."""
    n = len(voice); t = np.arange(n)/SR; rng = np.random.default_rng(1)
    pad = np.zeros(n)
    chords = [(55, 82.4, 130.8), (43.7, 87.3, 110), (49, 73.4, 116.5), (41.2, 82.4, 98)]
    seg = SR*16
    for i in range(0, n, seg):
        m = min(seg+SR*4, n-i); tt = np.arange(m)/SR
        env = np.minimum(1, np.minimum(tt/4, (m/SR-tt)/4)).clip(0)
        for f in chords[(i//seg) % 4]:
            pad[i:i+m] += env*(np.sin(2*np.pi*f*t[i:i+m]) + .5*np.sin(2*np.pi*f*1.004*t[i:i+m]) + .15*np.sin(2*np.pi*f*2*t[i:i+m]))/3
    noise = np.convolve(rng.standard_normal(n), np.ones(40)/40, "same")
    surf = noise*(.5+.5*np.sin(2*np.pi*t/9.14))**3
    bells = np.zeros(n)
    for i in range(SR*5, n-SR*4, SR*11):
        tt = np.arange(SR*4)/SR; f = rng.choice([440, 523.25, 587.33, 659.25])
        bells[i:i+len(tt)] += np.sin(2*np.pi*f*tt)*np.exp(-tt*1.4)*np.minimum(1, tt*80)
    bed = pad*.05 + surf*.12 + bells*.018
    win = SR//4
    env = np.convolve(np.abs(voice), np.ones(win)/win, "same")
    duck = 1 - .5*np.clip(env/.04, 0, 1)
    fade = np.minimum(1, np.minimum(t/2, (n/SR-t)/3)).clip(0)
    mix = voice*1.0 + bed*duck*fade
    return mix / max(1.0, np.abs(mix).max()/.97)

# ---------- per-worker frame drawing ----------
CACHE = {}
def layers(scene, W, H):
    if (scene, W, H) not in CACHE:
        CACHE.clear()
        bw, bh = int(W*1.1)//2*2, int(H*1.1)//2*2
        bg, fx = build(scene, bw, bh)
        yy, xx = np.mgrid[0:H, 0:W]
        vig = (1 - .55*np.clip((((xx/W-.5)**2 + (yy/H-.5)**2)*2)-.12, 0, 1)).astype(np.float32)[..., None]
        fog = None
        if fx.get("fog"):
            rng = np.random.default_rng(4)
            small = Image.fromarray((rng.random((9, 32))*255).astype(np.uint8)).resize((W*2, H//3), Image.BICUBIC)
            a = np.array(small, np.float32)*np.sin(np.linspace(0, math.pi, H//3))[:, None]*fx["fog"]
            rgba = np.zeros((H//3, W*2, 4), np.uint8); rgba[..., :3] = (150, 162, 186); rgba[..., 3] = a.clip(0, 255)
            fog = Image.fromarray(rgba).filter(ImageFilter.GaussianBlur(14))
        CACHE[(scene, W, H)] = (bg, fx, vig, fog)
    return CACHE[(scene, W, H)]

def animate(bg, fx, t, W, H):
    """Draw moving effects over a copy of the oversized background."""
    im = bg.copy(); bw, bh = im.size; u = min(bw, bh)
    s = 4                                   # effects are soft: draw at 1/4 size
    lay = Image.new("RGBA", (bw//s, bh//s)); d = ImageDraw.Draw(lay)
    if "beam" in fx:
        x, y, L = fx["beam"]
        phase = t*2*math.pi/9.14
        for off in (0, math.pi):
            c = math.cos(phase+off); face = max(0, math.sin(phase+off))
            ex = x + L*c; spread = bh*(.04 + .12*face)
            d.polygon([(x/s, y/s), (ex/s, (y-spread)/s), (ex/s, (y+spread)/s)], fill=(*AMBER, int(46+40*face)))
    if fx.get("rays"):
        for i in range(7):
            x = bw*(i/6) + math.sin(t*.3+i*1.7)*u*.08
            d.polygon([(x/s, 0), ((x+u*.05)/s, 0), ((x+u*.3)/s, bh/s), ((x+u*.12)/s, bh/s)], fill=(160, 235, 215, 22))
    if "beam" in fx or fx.get("rays"):
        im.alpha_composite(lay.filter(ImageFilter.GaussianBlur(3)).resize((bw, bh), Image.BILINEAR))
    d = ImageDraw.Draw(im, "RGBA"); rng = random.Random(2)
    if "water" in fx:
        hz = fx["water"][0]
        for i in range(380):
            z = rng.random()**1.7
            y = hz + z*(bh-hz); ln = u*(.006+.07*z); sp = (8+60*z)
            x = (rng.random()*bw + t*sp + math.sin(t+i)*10) % (bw+ln) - ln
            a = int((40+110*(1-abs(x/bw-.5)*2 if abs(x/bw-.5) < .5 else 0)) * (.6+.4*math.sin(t*2+i)))
            d.line((x, y, x+ln, y), fill=(150, 190, 215, max(0, a)), width=1+int(z*3))
    if fx.get("kelp"):
        for i in range(26):
            x0 = rng.random()*bw; hh = bh*rng.uniform(.12, .42)
            pts = [(x0 + math.sin(t*.9+i+k*.45)*u*.004*k, bh - hh*k/12) for k in range(13)]
            d.line(pts, fill=(3, 26, 26, 255), width=int(u*.012))
    for i in range(fx.get("bubbles", 0)):
        x = rng.random()*bw + math.sin(t+i)*8; r = rng.uniform(2, 7)
        y = bh - (rng.random()*bh + t*rng.uniform(30, 80)) % bh
        d.ellipse((x-r, y-r, x+r, y+r), outline=(190, 240, 235, 110), width=1)
    if "drips" in fx:
        x, y, hh = fx["drips"]
        for i in range(24):
            px = x + rng.uniform(-.2, .2)*hh
            py = y - hh*.6 + (rng.random()*hh*.6 + t*hh*.7) % (hh*.6)
            d.line((px, py, px, py+hh*.022), fill=(160, 200, 230, 170), width=2)
    for i in range(fx.get("snow", 0)):
        r = rng.uniform(2, 5.5)
        x = (rng.random()*bw + math.sin(t*1.1+i)*18) % bw
        y = (rng.random()*bh + t*(18+r*16)) % bh
        d.ellipse((x-r, y-r, x+r, y+r), fill=(255, 255, 255, int(70+r*26)))
    for i in range(fx.get("dust", 0)):
        x = (rng.random()*bw + t*rng.uniform(-9, 14)) % bw
        y = (rng.random()*bh + t*rng.uniform(-8, 6) + math.sin(t*.7+i)*9) % bh
        r = rng.uniform(.8, 2.4)
        d.ellipse((x-r, y-r, x+r, y+r), fill=(225, 225, 235, int(40+55*(.5+.5*math.sin(t*1.3+i)))))
    return im

def wrap(d, text, f, width):
    lines = [""]
    for w in text.split():
        test = (lines[-1]+" "+w).strip()
        if d.textlength(test, font=f) <= width or not lines[-1]: lines[-1] = test
        else: lines.append(w)
    return lines

def text_block(img, text, cy, px, color, style="Bold", a=255):
    W, H = img.size; lay = Image.new("RGBA", img.size); d = ImageDraw.Draw(lay)
    f = font(px, style); lines = wrap(d, text, f, W*.84)
    for i, l in enumerate(lines):
        d.text((W/2, cy+(i-(len(lines)-1)/2)*px*1.22), l, font=f, anchor="mm", fill=(*color, a),
               stroke_width=max(2, px//13), stroke_fill=(0, 0, 0, a))
    img.alpha_composite(lay)

def frame(scene, start, end, t, W, H, cap, card):
    bg, fx, vig, fog = layers(scene, W, H)
    im = animate(bg, fx, t, W, H)
    # slow push-in / drift; direction alternates by scene
    p = (t-start)/max(end-start, .1); flip = int(start) % 2
    z = 1.0 + .075*(p if flip else 1-p)
    cw, ch = im.width/z/1.012, im.height/z/1.012
    x0 = (im.width-cw)/2 + (p-.5)*(im.width-cw)*.7*(1 if flip else -1); y0 = (im.height-ch)/2
    im = im.transform((W, H), Image.EXTENT, (x0, y0, x0+cw, y0+ch), Image.BILINEAR)
    if fog:
        off = int((t*18) % W)
        im.alpha_composite(fog.crop((off, 0, off+W, fog.height)), (0, int(H*.56)))
    arr = np.asarray(im.convert("RGB"), np.float32)*vig
    grain = np.random.default_rng(int(t*FPS)).integers(-4, 5, (H//2, W//2), np.int8)
    arr += np.repeat(np.repeat(grain, 2, 0), 2, 1)[..., None]
    fade = min(1, (t-start)/.5, (end-t)/.5)
    im = Image.fromarray((arr*max(0, fade)).clip(0, 255).astype(np.uint8)).convert("RGBA")
    tall = H > W; u = min(W, H)
    if card:
        big, small = card
        text_block(im, big, H*.4, int(u*(.1 if tall else .11)), (240, 233, 214))
        text_block(im, small, H*.4+u*.17, int(u*.042), AMBER, "Italic")
    if cap:
        text_block(im, cap, H*(CAPTION_Y if tall else .895), int(u*(.064 if tall else .048)), (255, 255, 255))
    return im.convert("RGB")

def encode_part(job):
    path, W, H, first, last, scenes, caps, cards = job
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
        "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "22",
        "-pix_fmt", "yuv420p", "-threads", "2", path], stdin=subprocess.PIPE)
    for n in range(first, last):
        t = n/FPS
        scene, s, e = next((x for x in scenes if x[1] <= t < x[2]), scenes[-1])
        cap = next((c for a, b, c in caps if a <= t < b+.15), None)
        card = cards.get(scene)
        p.stdin.write(frame(scene, s, e, t, W, H, cap, card).tobytes())
    p.stdin.close(); assert p.wait() == 0

def stamp(t):
    ms = int(t*1000); return f"{ms//3600000:02}:{ms//60000%60:02}:{ms//1000%60:02},{ms%1000:03}"

def render(k, name, beats, W, H, pool, cards=None):
    voice, caps, scenes = narrate(k, beats)
    mix = score(voice)
    wav = f"{OUT}/{name}.wav"
    with wave.open(wav, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix*32767).astype(np.int16).tobytes())
    open(f"{OUT}/{name}.srt", "w").write("".join(f"{i}\n{stamp(a)} --> {stamp(b)}\n{c}\n\n" for i, (a, b, c) in enumerate(caps, 1)))
    custom = cards
    cards = {"title": (SERIES, "Part One: The Keeper"), "end": (SERIES, "Part Two: The Tide  -  coming soon")}
    if H > W: cards["end"] = (SERIES, "Part One is on the channel")
    if custom is not None: cards = custom
    total = int(len(voice)/SR*FPS); chunk = FPS*10
    jobs = [(f"{OUT}/{name}_{i:04}.mp4", W, H, a, min(a+chunk, total), scenes, caps, cards) for i, a in enumerate(range(0, total, chunk))]
    pool.map(encode_part, jobs, chunksize=1)
    lst = f"{OUT}/{name}.txt"; open(lst, "w").write("".join(f"file '{j[0]}'\n" for j in jobs))
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst, "-i", wav,
        "-c:v", "copy", "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", "48000", "-c:a", "aac", "-b:a", "192k",
        "-movflags", "+faststart", "-shortest", f"{OUT}/{name}.mp4"], check=True)
    for f in [j[0] for j in jobs] + [lst, wav]: os.remove(f)
    print(name, f"{total/FPS:.1f}s", flush=True)

def thumbnail():
    im = frame("lighthouse", 0, 20, 2.3, 1280, 720, None, None).convert("RGBA")
    for text, y, px, col in (("NEVER LET", 150, 104, (255, 255, 255)), ("IT GO OUT", 272, 122, AMBER)):
        lay = Image.new("RGBA", im.size); ImageDraw.Draw(lay).text((60, y), text, font=font(px), anchor="lm", fill=col, stroke_width=8, stroke_fill=(0, 0, 0))
        im.alpha_composite(lay)
    im.convert("RGB").save(f"{OUT}/thumbnail.jpg", quality=92)

if __name__ == "__main__":
    from kokoro_onnx import Kokoro
    os.makedirs(OUT, exist_ok=True)
    m = sys.argv[1]; only = sys.argv[2:]
    k = Kokoro(f"{m}/kokoro-v1.0.onnx", f"{m}/voices-v1.0.bin")
    thumbnail(); CACHE.clear()
    with Pool(os.cpu_count()) as pool:
        for name, s in SHORTS.items():
            if not only or name in only: render(k, name, s["beats"], 1080, 1920, pool)
        if not only or "episode1" in only: render(k, "episode1", EPISODE_1, 1920, 1080, pool)
