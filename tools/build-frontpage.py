#!/usr/bin/env python3
"""Build the news front page for 27 November 2026 (1024x1024).

Composes one image from a generated hero photo (oil refinery, no text)
plus original PIL-drawn newspaper layout: masthead with the date, the
lead headline over the photo, and six verified stories in a grid.
All text is drawn by this script, so every word is exact.
"""
from PIL import Image, ImageDraw, ImageFont, ImageFilter

WORK = "/home/hatch/workspace/makefun/news-image-work"
HERO_SRC = WORK + "/media-generation-hero-refinery-0-ed4ba8bf-a16b-4356-a978-09be0cb4b842.png"
OUT_PNG = WORK + "/entry.png"
OUT_JPG = WORK + "/entry.jpg"

W, H = 1024, 1024
PAPER = (250, 246, 238)
INK = (20, 20, 20)
RED = (138, 31, 31)
GREY = (68, 68, 68)
RULE = (20, 20, 20)

SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def draw_tracked(draw, xy, text, fnt, fill, tracking=2):
    """Draw text with extra letter spacing, return total width."""
    x, y = xy
    for ch in text:
        draw.text((x, y), ch, font=fnt, fill=fill)
        x += draw.textlength(ch, font=fnt) + tracking
    return x


def wrap(draw, text, fnt, max_w):
    words = text.split()
    lines, cur = [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if draw.textlength(t, font=fnt) <= max_w:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


page = Image.new("RGB", (W, H), PAPER)
d = ImageDraw.Draw(page)

# ---------- masthead ----------
d.line([(0, 8), (W, 8)], fill=RULE, width=2)
f_title = font(SERIF_B, 56)
title = "THE WORLD IN ONE DAY"
tw = d.textlength(title, font=f_title)
d.text(((W - tw) / 2, 16), title, font=f_title, fill=INK)
f_date = font(SANS_B, 27)
date = "FRIDAY, 27 NOVEMBER 2026"
dw = sum(d.textlength(c, font=f_date) + 2 for c in date) - 2
draw_tracked(d, ((W - dw) / 2, 84), date, f_date, RED, tracking=2)
d.line([(0, 118), (W, 118)], fill=RULE, width=3)
d.line([(0, 124), (W, 124)], fill=RULE, width=1)

# ---------- hero photo ----------
hero = Image.open(HERO_SRC).convert("RGB")
# crop to the 1024x388 aspect (2.639:1), keeping smoke column + fire
cw, ch = hero.size
crop_h = int(cw / (1024 / 388))
crop_y = 260
hero = hero.crop((0, crop_y, cw, crop_y + crop_h))
hero = hero.resize((1024, 388), Image.LANCZOS)
page.paste(hero, (0, 130))

# dark gradient at the bottom of the hero for the headline
overlay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
gd = ImageDraw.Draw(overlay)
for i in range(170):
    a = int(215 * (i / 170) ** 1.4)
    y = 130 + 388 - 170 + i
    gd.line([(0, y), (1024, y)], fill=(0, 0, 0, a))
page = Image.alpha_composite(page.convert("RGBA"), overlay).convert("RGB")
d = ImageDraw.Draw(page)

# headline over the hero
f_head = font(SANS_B, 44)
d.text((28, 130 + 388 - 168), "HOUTHIS STRIKE SAUDI OIL HUB", font=f_head, fill=(255, 255, 255))
d.text((28, 130 + 388 - 116), "AS OIL TOPS $95", font=f_head, fill=(255, 255, 255))
f_sub = font(SANS, 21)
d.text((28, 130 + 388 - 58),
       "Ras Tanura refinery hit; loadings halted as Gulf tensions flare",
       font=f_sub, fill=(235, 235, 235))

# ---------- story grid: 2 cols x 3 rows ----------
stories = [
    ("NEW ZEALAND  ·  POLITICS",
     "Coalition falls one seat short",
     "Luxon needs a new ally after the final count: 65 of 130 seats"),
    ("EGYPT  ·  DISASTER",
     "Cairo tanker fire kills 31",
     "Driver arrested after a fuel truck crash sets a highway ablaze"),
    ("SPACE  ·  TECHNOLOGY",
     "SpaceX cleared for 1m satellites",
     "US approves an orbital data-centre fleet in space"),
    ("UNITED STATES  ·  WEATHER",
     "Storms cut power to 800,000",
     "Thanksgiving travel chaos; Macy's parade moved"),
    ("GAZA  ·  CONFLICT",
     "Strikes kill nine in Gaza",
     "Deputy education minister among the dead"),
    ("MARKETS  ·  BLACK FRIDAY",
     "Shoppers chase $1,000 gift cards",
     "Black Friday doorbusters return to US stores"),
]

grid_top, grid_bottom = 536, 1000
col_x = [28, 536]
col_w = 460
row_h = (grid_bottom - grid_top) // 3
f_tag = font(SANS_B, 14)
f_h = font(SERIF_B, 22)
f_s = font(SANS, 16)

for i, (tag, head, summ) in enumerate(stories):
    r, c = divmod(i, 2)
    x = col_x[c]
    y = grid_top + r * row_h
    d.text((x, y), tag, font=f_tag, fill=RED)
    hy = y + 24
    for ln in wrap(d, head, f_h, col_w)[:2]:
        d.text((x, hy), ln, font=f_h, fill=INK)
        hy += 27
    sy = hy + 4
    for ln in wrap(d, summ, f_s, col_w)[:2]:
        d.text((x, sy), ln, font=f_s, fill=GREY)
        sy += 21

# rules between grid cells
d.line([(512, grid_top), (512, grid_bottom)], fill=(180, 175, 165), width=1)
for r in (1, 2):
    y = grid_top + r * row_h - 8
    d.line([(28, y), (996, y)], fill=(180, 175, 165), width=1)

page.save(OUT_PNG, optimize=True)
page.save(OUT_JPG, quality=88)
import os
print("png bytes:", os.path.getsize(OUT_PNG))
print("jpg bytes:", os.path.getsize(OUT_JPG))
print("size:", page.size)
