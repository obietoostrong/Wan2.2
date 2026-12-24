"""Vertical thumbnails for the One Last Chapter shorts."""
import os
from PIL import Image, ImageDraw
import render, art, xmas, xmas_day
from art import font, AMBER

ITEMS = [
 ("santa_short", xmas.build, "roof", "SANTA'S", "STUCK."),
 ("xmasday_short", xmas_day.build, "talks", "THE ELF", "IS BACK"),
 ("inland_short1", art.build, "lighthouse", "NO SEA.", "WHY?"),
 ("inland_short2", art.build, "logbook", "SHE'S ON", "THE STAIRS"),
 ("inland_short3", art.build, "sea", "THE SEA", "WANTS IT BACK"),
]
os.makedirs(f"{render.OUT}/thumbs_chapter", exist_ok=True)
sheet = Image.new("RGB", (360*len(ITEMS), 640))
for i, (name, build, scene, top, bottom) in enumerate(ITEMS):
    render.build = build; render.CACHE.clear()
    img = render.frame(scene, 0, 20, 4, 1080, 1920, None, None).convert("RGBA"); d = ImageDraw.Draw(img)
    for text, y, col in ((top, 340, (255, 255, 255)), (bottom, 510, AMBER)):
        px = 170
        while d.textlength(text, font=font(px)) > 1080*.86: px -= 4
        d.text((540, y), text, font=font(px), anchor="mm", fill=col, stroke_width=12, stroke_fill=(0, 0, 0))
    img.convert("RGB").save(f"{render.OUT}/thumbs_chapter/{name}.jpg", quality=92)
    sheet.paste(img.convert("RGB").resize((360, 640)), (i*360, 0))
sheet.save(f"{render.OUT}/thumbs_chapter/contact_sheet.jpg")
