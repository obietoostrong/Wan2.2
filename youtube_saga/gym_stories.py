"""Stronger Daily videos 2 to 5 (fiction). Usage: gym_stories.py MODEL_DIR [name ...]  (or --preview DIR)"""
import os, sys
from multiprocessing import Pool
from PIL import Image, ImageDraw
import gym, render
from art import gradient, glow, font, AMBER, INK

limb, athlete, barbell = gym.limb, gym.athlete, gym.barbell
RED, PAPER, BLUE = (200, 52, 56, 255), (244, 240, 232, 255), (120, 200, 255, 255)

def room(W, H):
    """The gym from video 1, without anyone in it."""
    return gym.build("empty", W, H)[0]

def night(W, H):
    img = gradient(W, H, [(0, (8, 10, 24)), (.7, (22, 24, 46)), (1, (10, 10, 18))])
    ImageDraw.Draw(img).rectangle((0, H*.69, W, H), fill=(14, 12, 20, 255))
    return img

def words(d, x, y, text, px, color, style="Bold"):
    d.text((x, y), text, font=font(int(px), style), anchor="mm", fill=color)

def shoe(d, x, floor, s, color=RED):
    d.rounded_rectangle((x, floor-s*.62, x+s*.5, floor-s*.1), s*.17, fill=color)
    d.rounded_rectangle((x, floor-s*.38, x+s, floor-s*.08), s*.15, fill=color)
    d.rounded_rectangle((x-s*.03, floor-s*.15, x+s*1.03, floor), s*.07, fill=PAPER)

def mirror(d, W, H, u, worn=False):
    x0, x1, y0, y1 = W*.22, W*.78, H*.15, H*.58
    d.rounded_rectangle((x0-u*.02, y0-u*.02, x1+u*.02, y1+u*.02), u*.03, fill=INK)
    d.rounded_rectangle((x0, y0, x1, y1), u*.02, fill=(96, 112, 140, 255))
    for k in (0, .09): d.line((x0+u*(.05+k), y0+u*.2, x0+u*(.16+k), y0+u*.05), fill=(170, 186, 210, 255), width=int(u*.008))
    nx, ny = W*.5, H*.25
    d.rectangle((nx-u*.2, ny-u*.11, nx+u*.2, ny+u*.11), fill=(214, 196, 130, 255) if worn else (255, 226, 120, 255))
    d.rectangle((nx-u*.05, ny-u*.13, nx+u*.05, ny-u*.09), fill=(230, 228, 220, 255))
    words(d, nx, ny-u*.035, "Just put on", u*.058, INK, "Italic")
    words(d, nx, ny+u*.045, "the shoes.", u*.058, INK, "Italic")

def treadmill(d, x, floor, u, col):
    d.rounded_rectangle((x-u*.2, floor, x+u*.18, floor+u*.05), u*.02, fill=INK)
    limb(d, [(x+u*.16, floor), (x+u*.14, floor-u*.29), (x+u*.07, floor-u*.32)], u*.022)
    d.line((x-u*.18, floor+u*.012, x+u*.16, floor+u*.012), fill=col, width=int(u*.008))

def runner(d, x, floor, u, col, tired=False, bud=False):
    hip = floor-u*.23
    limb(d, [(x, hip), (x+u*.085, floor-u*.13), (x+u*.05, floor-u*.015)], u*.042)
    limb(d, [(x, hip), (x-u*.055, floor-u*.115), (x-u*.15, floor-u*.08)], u*.042)
    sh = (x+u*.1, hip-u*.1) if tired else (x+u*.028, hip-u*.155)
    limb(d, [(x, hip), sh], u*.072)
    limb(d, [sh, (sh[0]+u*.075, sh[1]+u*.065), (sh[0]+u*.1, sh[1]+u*(.14 if tired else -.015))], u*.03)
    limb(d, [sh, (sh[0]-u*.085, sh[1]+u*.03), (sh[0]-u*.12, sh[1]+u*.11)], u*.03)
    hx, hy = sh[0]+u*.02, sh[1]-u*.075
    d.ellipse((hx-u*.05, hy-u*.05, hx+u*.05, hy+u*.05), fill=INK)
    d.arc((hx-u*.05, hy-u*.055, hx+u*.05, hy+u*.05), 180, 340, fill=col, width=int(u*.013))
    if bud: d.ellipse((hx-u*.018, hy-u*.006, hx+u*.004, hy+u*.016), fill=(255, 255, 255, 255))

def pair(d, W, floor, u, dana=False, other=False, **kw):
    for x, col, tired, bud in ((W*.28, AMBER, dana, False), (W*.73, BLUE, other, True)):
        treadmill(d, x, floor, u, col); runner(d, x, floor, u, col, tired, bud)

def alarm(img, cx, cy, r, ringing=True):
    if ringing: glow(img, cx, cy, r*2.1, (255, 90, 70), .5)
    d = ImageDraw.Draw(img)
    for k in (-1, 1):
        d.pieslice((cx+k*r*.7-r*.4, cy-r*1.33, cx+k*r*.7+r*.4, cy-r*.52), 180, 360, fill=RED)
        limb(d, [(cx+k*r*.55, cy+r*.82), (cx+k*r*.82, cy+r*1.12)], r*.16)
    d.ellipse((cx-r, cy-r, cx+r, cy+r), fill=RED)
    d.ellipse((cx-r*.86, cy-r*.86, cx+r*.86, cy+r*.86), fill=PAPER)
    d.line((cx, cy, cx+r*.25, cy+r*.43), fill=INK, width=int(r*.1))      # five o'clock
    d.line((cx, cy, cx, cy-r*.68), fill=INK, width=int(r*.07))
    d.ellipse((cx-r*.08, cy-r*.08, cx+r*.08, cy+r*.08), fill=INK)

def car(d, x, floor, u):
    """Habit drives; Jo rides."""
    d.polygon([(x-u*.24, floor-u*.17), (x-u*.15, floor-u*.33), (x+u*.15, floor-u*.33), (x+u*.27, floor-u*.17)], fill=RED)
    d.polygon([(x-u*.2, floor-u*.18), (x-u*.13, floor-u*.3), (x+u*.14, floor-u*.3), (x+u*.22, floor-u*.18)], fill=(255, 214, 140, 255))
    for hx in (-.07, .08):
        d.ellipse((x+u*(hx-.04), floor-u*.29, x+u*(hx+.04), floor-u*.21), fill=INK)
        d.pieslice((x+u*(hx-.06), floor-u*.22, x+u*(hx+.06), floor-u*.1), 180, 360, fill=INK)
    d.rectangle((x, floor-u*.31, x+u*.015, floor-u*.18), fill=RED)
    d.rounded_rectangle((x-u*.38, floor-u*.19, x+u*.4, floor-u*.05), u*.05, fill=RED)
    d.ellipse((x+u*.355, floor-u*.16, x+u*.395, floor-u*.12), fill=(255, 240, 180, 255))
    for k in (-.23, .24):
        d.ellipse((x+u*(k-.075), floor-u*.11, x+u*(k+.075), floor+u*.04), fill=INK)
        d.ellipse((x+u*(k-.028), floor-u*.063, x+u*(k+.028), floor-u*.007), fill=gym.STEEL)

def lifter(d, x, floor, u, up):
    """Lifter on the bench, seen from the side; up = how high the bar is, 0 to 1."""
    d.rounded_rectangle((x-u*.24, floor-u*.14, x+u*.12, floor-u*.1), u*.012, fill=gym.PAD)
    for k in (-.2, .07): d.rectangle((x+u*k, floor-u*.1, x+u*k+u*.022, floor), fill=INK)
    body = floor-u*.175
    limb(d, [(x-u*.11, body), (x+u*.07, body)], u*.075)
    limb(d, [(x+u*.07, body), (x+u*.17, floor-u*.25), (x+u*.2, floor)], u*.045)
    d.ellipse((x-u*.23, body-u*.055, x-u*.13, body+u*.045), fill=INK)
    bar = body-u*(.09+.2*up)
    limb(d, [(x-u*.09, body-u*.02), (x-u*(.17-.08*up), body-u*(.01+.14*up)), (x-u*.09, bar)], u*.034)
    barbell(d, x-u*.09, bar, u*.34, u, plates=True)

def build(scene, W, H):
    u = min(W, H); floor = H*.69; cx = W*.5
    img = night(W, H) if scene in ("alarm", "nonote", "quiet") else room(W, H)
    d = ImageDraw.Draw(img)
    # ---- Day One, Again
    if scene == "tally":
        d.rounded_rectangle((W*.14, H*.17, W*.86, H*.44), u*.02, fill=(36, 40, 52, 255))
        for i in range(11):
            g, k = divmod(i, 5); x = W*.22 + g*u*.22 + k*u*.032
            if i < 10 and k == 4:
                x0 = W*.22+g*u*.22; d.line((x0-u*.025, H*.33, x0+u*.125, H*.27), fill=PAPER, width=int(u*.012))
            else: d.line((x, H*.255, x, H*.345), fill=PAPER, width=int(u*.012))
        athlete(d, cx, floor+u*.02, u*.42)
    elif scene == "mirror":
        mirror(d, W, H, u); athlete(d, cx, floor+u*.02, u*.42)
    elif scene == "mailbox":
        d.rectangle((W*.77, floor-u*.22, W*.79, floor), fill=INK)
        d.rounded_rectangle((W*.69, floor-u*.34, W*.88, floor-u*.21), u*.05, fill=INK)
        d.rectangle((W*.85, floor-u*.42, W*.86, floor-u*.31), fill=RED); d.rectangle((W*.85, floor-u*.42, W*.91, floor-u*.38), fill=RED)
        athlete(d, W*.32, floor-u*.07, u*.4)
        for x in (W*.32-u*.11, W*.32+u*.03): shoe(d, x, floor-u*.055, u*.1)
    elif scene in ("yearlater", "end_shoes"):
        mirror(d, W, H, u, worn=True)
        shelf = H*.655
        d.rectangle((W*.08, shelf, W*.92, shelf+u*.018), fill=INK)
        for x, col in ((W*.12, (92, 76, 76, 255)), (W*.40, (112, 80, 78, 255)), (W*.68, RED)):
            for k in (0, u*.06): shoe(d, x+k, shelf-u*.03+k*.5, u*.13, col)
    # ---- The Treadmill Rivalry
    elif scene == "race":
        pair(d, W, floor, u)
    elif scene == "losing":
        pair(d, W, floor, u, dana=True)
        words(d, W*.28, H*.25, "18:00", u*.09, AMBER); words(d, W*.73, H*.25, "45:00", u*.09, BLUE)
    elif scene in ("lastday", "end_run"):
        treadmill(d, W*.28, floor, u, AMBER); athlete(d, W*.28, floor, u*.42)
        treadmill(d, W*.73, floor, u, BLUE); runner(d, W*.73, floor, u, BLUE, bud=True)
    elif scene == "earbud":
        athlete(d, W*.27, floor, u*.42, arms=False); athlete(d, W*.7, floor, u*.42, arms=False)
        for x in (W*.27, W*.7):
            limb(d, [(x+u*.045, floor-u*.3), (x+u*.085, floor-u*.19)], u*.024)
        limb(d, [(W*.27-u*.045, floor-u*.3), (W*.27-u*.085, floor-u*.19)], u*.024)
        limb(d, [(W*.7-u*.045, floor-u*.3), (W*.7-u*.15, floor-u*.3), (W*.7-u*.17, floor-u*.4)], u*.024)
        bx, by = W*.7-u*.175, floor-u*.43
        glow(img, bx, by, u*.09, (255, 255, 255), .8); d = ImageDraw.Draw(img)
        d.ellipse((bx-u*.02, by-u*.02, bx+u*.02, by+u*.02), fill=PAPER)
        d.rounded_rectangle((bx-u*.006, by, bx+u*.008, by+u*.06), u*.006, fill=PAPER)
    # ---- 5:00 A.M.
    elif scene == "alarm":
        d.rectangle((W*.2, floor-u*.12, W*.8, floor-u*.085), fill=(70, 50, 48, 255))
        for k in (.23, .75): d.rectangle((W*k, floor-u*.09, W*k+u*.02, floor+u*.06), fill=(70, 50, 48, 255))
        alarm(img, cx, floor-u*.31, u*.16); d = ImageDraw.Draw(img)
        words(d, cx, H*.2, "5:00", u*.17, AMBER)
    elif scene == "nonote":
        glow(img, cx, floor-u*.3, u*.5, (255, 214, 150), .35); d = ImageDraw.Draw(img)
        d.rectangle((cx-u*.12, floor-u*.19, cx+u*.12, floor-u*.16), fill=INK)
        d.rectangle((cx-u*.12, floor-u*.42, cx-u*.09, floor), fill=INK)
        d.rectangle((cx+u*.095, floor-u*.17, cx+u*.12, floor), fill=INK)
        for k in (.38, .32): d.rectangle((cx-u*.12, floor-u*k, cx-u*.02, floor-u*(k-.018)), fill=INK)
        words(d, cx, H*.24, "MOTIVATION", u*.085, (110, 114, 140, 255))
    elif scene == "quiet":
        d.rounded_rectangle((cx-u*.19, H*.16, cx+u*.19, H*.56), u*.05, fill=INK)
        d.rounded_rectangle((cx-u*.17, H*.18, cx+u*.17, H*.54), u*.035, fill=(52, 62, 96, 255))
        words(d, cx, H*.25, "5:04", u*.11, PAPER)
        words(d, cx, H*.36, "No missed calls", u*.038, (190, 196, 214, 255))
        words(d, cx, H*.40, "No messages", u*.038, (190, 196, 214, 255))
    elif scene == "drive":
        car(d, cx, floor+u*.04, u)
        for i, k in enumerate((.29, .21, .13)):
            d.line((W*(.04+.02*i), floor-u*k, W*(.12+.02*i), floor-u*k), fill=(200, 190, 200, 255), width=int(u*.008))
        words(d, cx, H*.2, "Driver: HABIT", u*.075, PAPER)
    elif scene == "end_car":
        car(d, cx, floor+u*.04, u)
    # ---- The Last Rep
    elif scene in ("onemore", "three", "didthree", "stare", "again", "end_rep"):
        up = {"onemore": .15, "three": 0, "didthree": 1, "stare": 0, "again": .55, "end_rep": 1}[scene]
        lifter(d, W*.42, floor, u, up)
        athlete(d, W*.8, floor+u*.02, u*.46, arms=scene != "onemore" and scene != "again")
        if scene in ("onemore", "again"):
            limb(d, [(W*.8+u*.05, floor-u*.32), (W*.8+u*.1, floor-u*.2)], u*.028)
            limb(d, [(W*.8-u*.05, floor-u*.32), (W*.8-u*.12, floor-u*.33), (W*.8-u*.13, floor-u*.46)], u*.028)
        if scene == "didthree":
            for i in range(3): words(d, W*.3+i*u*.2, H*.23, "+1", u*.1, AMBER)
        if scene == "stare":
            for k in (0, 1):
                d.line((W*.3+u*.03*k, floor-u*.3, W*.6+u*.03*k, floor-u*.39), fill=(255, 255, 255, 110), width=int(u*.004))
    else:
        raise ValueError(scene)
    return img, {"dust": 90}

# An empty last line gives a silent end card after the punchline.
STORIES = {
 "gym_day_one": [
  ("tally", "Marcus had started over eleven times."),
  ("mirror", "On the twelfth, he wrote one rule on his mirror: \"Just put on the shoes.\""),
  ("mailbox", "Some days he only walked to the mailbox."),
  ("yearlater", "A year later the rule was still there, and the shoes had been replaced twice."),
  ("end_shoes", ""),
 ],
 "gym_treadmill": [
  ("race", "For three weeks, Dana raced the woman on the next treadmill."),
  ("losing", "She never won."),
  ("lastday", "On the last day she finally said, \"You're impossible to beat.\""),
  ("earbud", "The woman pulled out an earbud."),
  ("earbud", "\"We were racing?\""),
  ("end_run", ""),
 ],
 "gym_five_am": [
  ("alarm", "The alarm went off."),
  ("nonote", "Motivation did not show up."),
  ("quiet", "It hadn't called or left a note."),
  ("drive", "So Jo went to the gym with Habit, who is less exciting but owns a car."),
  ("end_car", ""),
 ],
 "gym_last_rep": [
  ("onemore", "\"One more,\" said the coach."),
  ("three", "\"You said that three reps ago.\""),
  ("didthree", "\"And you did three reps you didn't think you had.\""),
  ("stare", "She stared at him."),
  ("stare", "\"That's manipulation.\""),
  ("again", "\"That's one more.\""),
  ("end_rep", ""),
 ],
}

render.build, render.score, render.SPEED = build, gym.score, .94

if __name__ == "__main__":
    os.makedirs(render.OUT, exist_ok=True)
    if sys.argv[1] == "--preview":
        for name, beats in STORIES.items():
            shots = list({s: t for s, t in beats if t}.items()) + [(beats[-1][0], "")]
            sheet = Image.new("RGB", (360*len(shots), 640))
            for i, (s, t) in enumerate(shots):
                cap = render.split(t)[0] if t else None
                card = None if t else ("SHOW UP", "one rep at a time")
                sheet.paste(render.frame(s, 0, 10, 3, 1080, 1920, cap, card).resize((360, 640)), (i*360, 0))
            sheet.save(f"{sys.argv[2]}/{name}.jpg")
        sys.exit()
    from kokoro_onnx import Kokoro
    m, only = sys.argv[1], sys.argv[2:]
    k = Kokoro(f"{m}/kokoro-v1.0.onnx", f"{m}/voices-v1.0.bin")
    with Pool(os.cpu_count()) as pool:
        for name, beats in STORIES.items():
            if not only or name in only:
                cards = {beats[-1][0]: ("SHOW UP", "one rep at a time")}
                render.render(k, name, beats, 1080, 1920, pool, cards)
