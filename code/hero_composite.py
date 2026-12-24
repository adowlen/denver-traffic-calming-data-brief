# Hero: PIL-drawn stylized street-intersection scene (roads, curb extensions, a traffic circle,
# crosswalks, a bike lane) in the Machine Readable brand palette, with the headline figure
# composited over a clean dark scrim band at top. The scene art is saved to hero_source/;
# the composited hero is saved as hero.png.
import os
from PIL import Image, ImageDraw, ImageFont

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CHARCOAL = (43, 43, 43)
DARK = (24, 24, 24)
AMBER = (245, 158, 11)
TEAL = (15, 118, 110)
TEAL_LT = (45, 160, 148)
WHITE = (245, 245, 245)
ROAD = (58, 58, 58)
SIDEWALK = (105, 105, 100)
GREEN = (52, 92, 62)

W, H = 1600, 1000
img = Image.new("RGB", (W, H), GREEN)
d = ImageDraw.Draw(img)

# --- street grid: one vertical and one horizontal road crossing lower 2/3 ---
vx0, vx1 = 620, 1020          # vertical road
hy0, hy1 = 430, 760           # horizontal road
d.rectangle([0, hy0, W, hy1], fill=ROAD)
d.rectangle([vx0, 300, vx1, H], fill=ROAD)
# sidewalks
for r in ([0, hy0 - 26, W, hy0], [0, hy1, W, hy1 + 26], [vx0 - 26, 300, vx0, H], [vx1, 300, vx1 + 26, H]):
    d.rectangle(r, fill=SIDEWALK)
# blocks / buildings in corners
for r in ([40, 330, 560, 400], [1090, 330, 1560, 400], [40, 810, 560, 960], [1090, 810, 1560, 960]):
    d.rectangle(r, fill=(74, 70, 64))
    d.rectangle(r, outline=(130, 124, 112), width=3)
# trees
for (x, y) in [(120, 360), (300, 350), (1480, 360), (1300, 870), (200, 880), (480, 350)]:
    d.ellipse([x - 26, y - 26, x + 26, y + 26], fill=(38, 74, 46), outline=(70, 110, 78), width=3)

# --- traffic circle at the intersection ---
cx, cy, cr = (vx0 + vx1) // 2, (hy0 + hy1) // 2, 92
d.ellipse([cx - cr - 14, cy - cr - 14, cx + cr + 14, cy + cr + 14], fill=SIDEWALK)
d.ellipse([cx - cr, cy - cr, cx + cr, cy + cr], fill=(64, 104, 66))
d.ellipse([cx - 30, cy - 30, cx + 30, cy + 30], fill=AMBER)
# --- curb extensions (amber/teal corner build-outs on the horizontal street) ---
for (x0, y0, x1, y1) in [(vx0 - 150, hy0 - 8, vx0, hy0 + 66), (vx1, hy0 - 8, vx1 + 150, hy0 + 66),
                          (vx0 - 150, hy1 - 66, vx0, hy1 + 8), (vx1, hy1 - 66, vx1 + 150, hy1 + 8)]:
    d.rectangle([x0, y0, x1, y1], fill=TEAL)
    d.rectangle([x0, y0, x1, y1], outline=TEAL_LT, width=3)
    for px in range(x0 + 16, x1 - 8, 34):  # flex posts
        d.ellipse([px - 5, (y0 + y1) // 2 - 5, px + 5, (y0 + y1) // 2 + 5], fill=WHITE)
# --- crosswalks (zebra stripes) ---
for x in range(vx0 + 18, vx1 - 30, 44):
    d.rectangle([x, hy0 + 14, x + 24, hy0 + 52], fill=WHITE)
    d.rectangle([x, hy1 - 52, x + 24, hy1 - 14], fill=WHITE)
for y in range(hy0 + 16, hy1 - 28, 40):
    d.rectangle([vx0 + 14, y, vx0 + 50, y + 22], fill=WHITE)
    d.rectangle([vx1 - 50, y, vx1 - 14, y + 22], fill=WHITE)
# --- bike lane (teal band on horizontal road, east side) + bike glyph box ---
d.rectangle([vx1 + 180, hy1 - 92, W, hy1 - 30], fill=TEAL)
d.rectangle([vx1 + 180, hy1 - 92, W, hy1 - 88], fill=WHITE)
for x in range(vx1 + 210, W - 40, 90):
    d.polygon([(x, hy1 - 61), (x + 26, hy1 - 74), (x + 26, hy1 - 48)], fill=WHITE)
# lane dashes
for x in range(20, vx0 - 190, 70):
    d.rectangle([x, (hy0 + hy1) // 2 - 4, x + 40, (hy0 + hy1) // 2 + 4], fill=(220, 220, 220))
for y in range(810, H - 50, 70):
    d.rectangle([(vx0 + vx1) // 2 - 4, y, (vx0 + vx1) // 2 + 4, y + 40], fill=(220, 220, 220))
# stop bars
d.rectangle([vx0 + 30, hy1 + 34, vx1 - 30, hy1 + 46], fill=WHITE)

img.save(PKG + "/hero_source/hero_art.png")

# --- scrim band + headline text ---
scrim = Image.new("RGB", (W, 300), DARK)
img.paste(scrim, (0, 0))
d = ImageDraw.Draw(img)
d.rectangle([0, 296, W, 300], fill=AMBER)

def font(sz, bold=True):
    p = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
    try:
        return ImageFont.truetype(p, sz)
    except Exception:
        return ImageFont.load_default()

d.text((56, 42), "100% sit on neighborhood bikeways", font=font(72), fill=AMBER)
d.text((56, 140), "382 of 382 Denver traffic calming facilities, built and planned", font=font(40), fill=WHITE)
d.text((56, 205), "Source: Denver Open Data Catalog, Traffic Calming Facilities (layer 383), pulled 2026-12-24", font=font(27, bold=False), fill=(170, 215, 210))
d.text((56, 930), "Machine Readable - Denver traffic calming, 2026-12-24", font=font(26, bold=False), fill=WHITE)
img.save(PKG + "/hero.png")
print(img.size)
