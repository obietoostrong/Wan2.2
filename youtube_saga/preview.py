import sys
from PIL import Image
from render import frame
names = "lighthouse lighthouse_close title night road road_night village salt letter logbook house well sea underwater door stairs lamp end".split()
for W, H, tw, th, cols, out in ((1920, 1080, 480, 270, 3, "wide"), (1080, 1920, 270, 480, 6, "tall")):
    sheet = Image.new("RGB", (tw*cols, th*((len(names)+cols-1)//cols)))
    for i, n in enumerate(names):
        card = ("THE INLAND LIGHT", "Part One: The Keeper") if n in ("title", "end") else None
        sheet.paste(frame(n, 0, 10, 3.0, W, H, "She knelt and touched it. It was salt.", card).resize((tw, th)), ((i % cols)*tw, (i//cols)*th))
    sheet.save(f"{sys.argv[1]}/{out}.jpg", quality=85)
