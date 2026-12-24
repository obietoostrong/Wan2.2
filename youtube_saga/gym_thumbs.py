"""Vertical thumbnails for the five Stronger Daily stories."""
import os
from PIL import Image, ImageDraw
import gym, render
from art import font, glow, AMBER, INK

W, H, U = 1080, 1920, 1080
FLOOR = H*.74

def base(scene="empty"):
    return gym.build(scene, W, H)[0]

def shoes():
    img = base(); glow(img, W*.5, FLOOR-150, 500, AMBER, .35); d = ImageDraw.Draw(img)
    for x in (270, 640):
        d.rounded_rectangle((x, FLOOR-190, x+150, FLOOR-40), 50, fill=(200, 52, 56, 255))
        d.rounded_rectangle((x, FLOOR-120, x+290, FLOOR-30), 45, fill=(200, 52, 56, 255))
        d.rounded_rectangle((x-8, FLOOR-52, x+300, FLOOR), 22, fill=(240, 238, 232, 255))
        for i in range(3): d.line((x+110+i*38, FLOOR-135+i*8, x+150+i*38, FLOOR-95+i*8), fill=(255, 255, 255, 255), width=10)
    return img

def treadmills():
    img = base(); d = ImageDraw.Draw(img)
    for x, col in ((300, AMBER), (780, (120, 200, 255))):
        d.rounded_rectangle((x-210, FLOOR, x+190, FLOOR+60), 25, fill=INK)
        gym.limb(d, [(x+170, FLOOR), (x+150, FLOOR-330), (x+70, FLOOR-360)], 26)
        gym.limb(d, [(x, FLOOR-260), (x+95, FLOOR-150), (x+60, FLOOR-20)], 46)
        gym.limb(d, [(x, FLOOR-260), (x-60, FLOOR-130), (x-170, FLOOR-90)], 46)
        gym.limb(d, [(x, FLOOR-260), (x+30, FLOOR-430)], 80)
        gym.limb(d, [(x+25, FLOOR-410), (x+110, FLOOR-340), (x+140, FLOOR-430)], 32)
        gym.limb(d, [(x+25, FLOOR-410), (x-70, FLOOR-380), (x-110, FLOOR-290)], 32)
        d.ellipse((x-5, FLOOR-560, x+105, FLOOR-450), fill=INK)
        d.arc((x-5, FLOOR-565, x+105, FLOOR-450), 180, 340, fill=(*col, 255), width=14)
    return img

def alarm():
    img = base(); glow(img, W*.5, FLOOR-330, 560, (255, 90, 70), .5); d = ImageDraw.Draw(img)
    cx, cy, r = W*.5, FLOOR-300, 270
    for k in (-1, 1):
        d.pieslice((cx+k*190-110, cy-r-90, cx+k*190+110, cy-r+130), 180, 360, fill=(200, 52, 56, 255))
        gym.limb(d, [(cx+k*150, cy+220), (cx+k*220, cy+300)], 45)
    d.ellipse((cx-r, cy-r, cx+r, cy+r), fill=(200, 52, 56, 255))
    d.ellipse((cx-r+35, cy-r+35, cx+r-35, cy+r-35), fill=(244, 240, 232, 255))
    d.line((cx, cy, cx+68, cy+118), fill=INK, width=26)   # hour hand at 5
    d.line((cx, cy, cx, cy-180), fill=INK, width=18)
    d.ellipse((cx-22, cy-22, cx+22, cy+22), fill=INK)
    return img

def last_rep():
    img = base(); d = ImageDraw.Draw(img)
    gym.athlete(d, 830, FLOOR, 640)
    d.rounded_rectangle((100, FLOOR-170, 620, FLOOR-110), 25, fill=gym.PAD)
    for x in (150, 560): d.rectangle((x, FLOOR-110, x+28, FLOOR), fill=INK)
    gym.limb(d, [(200, FLOOR-205), (430, FLOOR-200), (540, FLOOR-330), (600, FLOOR-20)], 62)
    d.ellipse((110, FLOOR-280, 220, FLOOR-170), fill=INK)
    for x in (260, 330): gym.limb(d, [(x, FLOOR-220), (x+10, FLOOR-330), (x, FLOOR-430)], 36)
    gym.barbell(d, 300, FLOOR-440, 560, U, plates=True)
    return img

THUMBS = [
 ("1_bench_three", base("bench"), "ONLY THE", "BAR?"),
 ("2_day_one", shoes(), "DAY ONE.", "AGAIN."),
 ("3_treadmill", treadmills(), "WE WERE", "RACING?"),
 ("4_five_am", alarm(), "MOTIVATION", "NO-SHOW"),
 ("5_last_rep", last_rep(), "ONE", "MORE."),
]

os.makedirs(f"{render.OUT}/thumbs", exist_ok=True)
sheet = Image.new("RGB", (360*5, 640))
for i, (name, img, top, bottom) in enumerate(THUMBS):
    d = ImageDraw.Draw(img)
    for text, y, col in ((top, 340, (255, 255, 255)), (bottom, 510, AMBER)):
        px = 170
        while d.textlength(text, font=font(px)) > W*.86: px -= 4
        d.text((W/2, y), text, font=font(px), anchor="mm", fill=col, stroke_width=12, stroke_fill=(0, 0, 0))
    img.convert("RGB").save(f"{render.OUT}/thumbs/{name}.jpg", quality=92)
    sheet.paste(img.convert("RGB").resize((360, 640)), (i*360, 0))
sheet.save(f"{render.OUT}/thumbs/contact_sheet.jpg")
