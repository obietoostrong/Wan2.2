"""'The Elf Who Negotiated Christmas', sequel. Usage: xmas_day.py MODEL_DIR  (or --preview DIR)"""
import os, sys
from multiprocessing import Pool
from PIL import Image, ImageDraw
import render, xmas
from xmas import E, R, P, elf, girl, room, tree, DARK, WHITE, SKIN, RED, GREEN, GOLD, AMBER
from art import font, glow

def parent(d, x, y, s, shirt, hair, long=False):
    """Seated grown-up, face centre at (x, y)."""
    if long: E(d, x, y+s*.25, s*.72, s*.9, hair)
    E(d, x, y+s*1.55, s*.95, s*1.05, shirt); E(d, x, y, s*.55, s*.6, SKIN)
    P(d, [(x-s*.58, y-s*.12), (x, y-s*.75), (x+s*.58, y-s*.12), (x+s*.3, y-s*.42), (x-s*.3, y-s*.42)], hair)
    for k in (-.2, .2): E(d, x+s*k, y-s*.04, s*.065, s*.085, DARK)
    d.line((x-s*.14, y+s*.27, x+s*.14, y+s*.27), fill=DARK, width=max(3, int(s*.06)))
    R(d, x-s*.2, y+s*1.05, x+s*.2, y+s*1.5, WHITE); d.arc((x+s*.12, y+s*1.12, x+s*.42, y+s*1.4), 270, 90, fill=WHITE, width=max(3, int(s*.07)))

def table(d, W, y, u):
    R(d, W*.5-u*.46, y, W*.5+u*.46, y+u*.04, (150, 100, 62, 255))
    for k in (-.4, .38): R(d, W*.5+u*k, y+u*.04, W*.5+u*k+u*.03, y+u*.3, (110, 72, 46, 255))

def build(scene, W, H):
    u = min(W, H)
    if scene in ("parents", "talks", "deal"):
        img, d = room(W, H); tree(img, W*.86, H*.8, u*.42); d = ImageDraw.Draw(img)
        ty = H*.72
        if scene == "parents":
            parent(d, W*.5-u*.22, ty-u*.3, u*.15, (90, 120, 170, 255), (60, 40, 30, 255), long=True)
            parent(d, W*.5+u*.22, ty-u*.3, u*.15, (120, 130, 90, 255), (40, 30, 28, 255))
            table(d, W, ty, u)
        elif scene == "talks":
            table(d, W, ty, u); elf(d, W*.5, ty, u*.5); girl(d, W*.5-u*.38, H*.93, u*.3, racket=False)
        else:
            table(d, W, ty, u)
            x0, x1, y0 = W*.5-u*.3, W*.5+u*.3, H*.26
            R(d, x0, y0, x1, y0+u*.56, (248, 240, 214, 255))
            d.text((W*.5, y0+u*.07), "AGREEMENT", font=font(int(u*.062)), anchor="mm", fill=DARK)
            for i, line in enumerate(['1. No more "we\'ll see."', "2. Yes means yes.", "3. No means no,", "    with a reason."]):
                d.text((x0+u*.04, y0+u*(.17+i*.08)), line, font=font(int(u*.045), "Regular"), anchor="lm", fill=DARK)
            d.line((x0+u*.06, y0+u*.5, x1-u*.06, y0+u*.5), fill=DARK, width=3)
            E(d, x1-u*.1, y0+u*.47, u*.045, u*.045, RED)
        glow(img, W*.5, H*.3, u*.6, AMBER, .2)
        return img, {"dust": 50}
    return xmas.build(scene, W, H)

LONG = [
 ("outside", "Nutmeg had promised to be in touch on December the twenty sixth. She arrived on the twenty fifth, for the holiday pay."),
 ("title", "This is the negotiation."),
 ("morning", "At six oh five on Christmas morning, Priya's parents came downstairs in matching pyjamas, expecting joy."),
 ("talks", "Instead, there was an elf standing on the coffee table."),
 ("parents", "Is that real? said Priya's mum. Don't make eye contact, said Priya's dad."),
 ("talks", "Good morning, said Nutmeg. I represent the child. She opened a folder. We are here about, we'll see."),
 ("parents", "We'll see about what? said Dad. And that, said Nutmeg, is exactly the sort of thing I mean."),
 ("elf", "Over the last twelve months, you have said, we'll see, four hundred and eleven times. Puppy. We'll see. Sleepover. We'll see. Is Grandma a hundred? We'll see."),
 ("parents", "That last one was a misunderstanding, said Mum."),
 ("talks", "My client has seen nothing, said Nutmeg. Not one thing."),
 ("parents", "Dad folded his arms. And if we don't sign? Nutmeg did not blink. Then she asks why. After every sentence. Until New Year."),
 ("parents", "Mum picked up the pen."),
 ("girl", "Wait, said Priya. I want a puppy clause."),
 ("talks", "We can put it in, said Nutmeg. Parents will consider a puppy. Consider! said Dad. That's just, we'll see, wearing a tie."),
 ("elf", "Nutmeg stared at him for a long moment. You're good, she said. Have you ever thought about union work?"),
 ("deal", "They signed at seven fifteen. No more, we'll see. Yes means yes. No means no, with a reason."),
 ("morning", "It was the finest Christmas the family ever had, mostly because nobody could postpone anything."),
 ("santa", "Back at the North Pole, Santa asked how it went. Very well, said Nutmeg. They'd like to know if you're hiring."),
 ("santa", "Santa thought about it. We'll see, he said."),
 ("end", "Nutmeg reached for her clipboard."),
]

SHORT = [
 ("talks", "It's Christmas morning, and there's an elf on your coffee table. She's here about, we'll see."),
 ("elf", "You said it four hundred and eleven times this year."),
 ("parents", "And if we don't sign?"),
 ("talks", "Then your child asks why. After every sentence. Until New Year."),
 ("parents", "Mum picked up the pen."),
 ("end", "Full story on the channel."),
]

CARDS = {"title": ("THE ELF WHO NEGOTIATED", "Christmas"), "end": ("MERRY CHRISTMAS", 'How often do you say "we\'ll see"?')}
render.build, render.score, render.SPEED = build, xmas.score, 1.02

def thumb():
    im = render.frame("talks", 0, 20, 4, 1280, 720, None, None).convert("RGBA"); d = ImageDraw.Draw(im)
    for i, (text, c) in enumerate((("THE ELF", (255, 255, 255)), ("IS BACK", AMBER))):
        d.text((45, 100+i*115), text, font=font(100), anchor="lm", fill=c, stroke_width=9, stroke_fill=(0, 0, 0))
    im.convert("RGB").save(f"{render.OUT}/xmasday_thumbnail.jpg", quality=92)

if __name__ == "__main__":
    os.makedirs(render.OUT, exist_ok=True)
    if sys.argv[1] == "--preview":
        sheet = Image.new("RGB", (480*3+270*3, 480))
        for i, n in enumerate(("parents", "talks", "deal")):
            sheet.paste(render.frame(n, 0, 10, 3, 1920, 1080, "Is that real?", None).resize((480, 270)), (i*480, 0))
            sheet.paste(render.frame(n, 0, 10, 3, 1080, 1920, "Is that real?", None).resize((270, 480)), (1440+i*270, 0))
        thumb(); sheet.paste(Image.open(f"{render.OUT}/xmasday_thumbnail.jpg").resize((360, 202)), (0, 275))
        sheet.save(f"{sys.argv[2]}/xd.jpg"); sys.exit()
    from kokoro_onnx import Kokoro
    k = Kokoro(f"{sys.argv[1]}/kokoro-v1.0.onnx", f"{sys.argv[1]}/voices-v1.0.bin")
    thumb(); render.CACHE.clear()
    with Pool(os.cpu_count()) as pool:
        render.render(k, "xmasday_short", SHORT, 1080, 1920, pool, {"end": CARDS["end"]})
        render.render(k, "xmasday_full", LONG, 1920, 1080, pool, CARDS)
