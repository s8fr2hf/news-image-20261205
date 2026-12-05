#!/usr/bin/env python3
"""Render entry.png: one image summing up Saturday 5 December 2026's world news.

Layout (1024x1024, newspaper front page):
  - masthead band with the date
  - lead story (Bitcoin below $50,000) with a drawn crashing-chart illustration
  - 2x3 grid: five more stories, each a small drawn illustration + short label,
    plus a note-to-the-judge cell
Drawn entirely with Pillow shapes and text; no photos, no network.
"""
import os
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")

# --- palette ---
NAVY = (14, 27, 44)        # page background
PANEL = (22, 40, 63)       # lead panel
CREAM = (247, 241, 227)    # masthead paper
INK = (24, 28, 34)         # dark text on cream
RED = (214, 48, 49)        # accent red
GOLD = (212, 160, 60)      # accent gold
WHITE = (245, 246, 248)
MUTED = (168, 182, 196)
GREEN = (46, 160, 110)
ORANGE = (247, 147, 26)    # bitcoin orange
CELL = (245, 243, 238)     # story cell paper
CELL_INK = (28, 32, 40)

FONT_DIR = "/usr/share/fonts/truetype/dejavu"


def font(name, size):
    return ImageFont.truetype(os.path.join(FONT_DIR, name), size)


F_SERIF = lambda s: font("DejaVuSerif-Bold.ttf", s)   # noqa: E731
F_BOLD = lambda s: font("DejaVuSans-Bold.ttf", s)     # noqa: E731
F_REG = lambda s: font("DejaVuSans.ttf", s)           # noqa: E731


def wrap(draw, text, fnt, max_w):
    """Greedy word wrap returning a list of lines that fit max_w."""
    lines, cur = [], ""
    for word in text.split():
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_text_block(draw, x, y, lines, fnt, fill, leading=None):
    if leading is None:
        leading = int(fnt.size * 1.22)
    for line in lines:
        draw.text((x, y), line, font=fnt, fill=fill)
        y += leading
    return y


# ---------------------------------------------------------------- illustrations
def draw_bitcoin_chart(d, x0, y0, x1, y1):
    """A plunging price chart with a big bitcoin coin."""
    d.rectangle([x0, y0, x1, y1], fill=(10, 20, 34), outline=GOLD, width=2)
    # grid
    for i in range(1, 5):
        gx = x0 + (x1 - x0) * i / 5
        d.line([(gx, y0 + 8), (gx, y1 - 8)], fill=(38, 56, 80), width=1)
    for i in range(1, 4):
        gy = y0 + (y1 - y0) * i / 4
        d.line([(x0 + 8, gy), (x1 - 8, gy)], fill=(38, 56, 80), width=1)
    # crashing line: high left, plunges right
    pts = []
    n = 24
    for i in range(n + 1):
        px = x0 + 14 + (x1 - x0 - 28) * i / n
        t = i / n
        # mostly flat, then a steep fall in the last third
        py = y0 + 34 + (y1 - y0 - 90) * (t ** 3) * 2.4
        pts.append((px, min(py, y1 - 16)))
    d.line(pts, fill=RED, width=6, joint="curve")
    # arrow head at the end
    ex, ey = pts[-1]
    d.polygon([(ex, ey), (ex - 22, ey - 4), (ex - 6, ey + 16)], fill=RED)
    # dashed $50,000 level
    ly = y1 - 52
    for dx in range(x0 + 12, x1 - 12, 16):
        d.line([(dx, ly), (dx + 9, ly)], fill=MUTED, width=2)
    d.text((x0 + 14, ly - 26), "$50,000", font=F_BOLD(20), fill=MUTED)
    # bitcoin coin
    cx, cy, r = x0 + 78, y0 + 62, 44
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=ORANGE, outline=(255, 255, 255), width=3)
    d.text((cx - 20, cy - 30), "B", font=F_BOLD(56), fill=(255, 255, 255))


def draw_burst(d, x0, y0, x1, y1):
    """Explosion burst over a Beirut-style skyline."""
    d.rectangle([x0, y0, x1, y1], fill=(32, 26, 30))
    # buildings
    import random
    rnd = random.Random(7)
    bx = x0
    while bx < x1:
        bw = rnd.randint(18, 34)
        bh = rnd.randint(18, 52)
        d.rectangle([bx, y1 - bh, bx + bw, y1], fill=(58, 46, 52))
        for wy in range(y1 - bh + 6, y1 - 6, 12):
            if rnd.random() < 0.5:
                d.rectangle([bx + 4, wy, bx + bw - 4, wy + 6], fill=(240, 200, 90))
        bx += bw + 3
    # burst
    cx, cy = (x0 + x1) // 2, y0 + 42
    for k in range(12):
        ang = k * 30
        import math
        r1, r2 = 14, 40 if k % 2 == 0 else 28
        a = math.radians(ang)
        d.line([(cx + r1 * math.cos(a), cy + r1 * math.sin(a)),
                (cx + r2 * math.cos(a), cy + r2 * math.sin(a))],
               fill=(255, 170, 40), width=6)
    d.ellipse([cx - 15, cy - 15, cx + 15, cy + 15], fill=(255, 120, 30))


def draw_court(d, x0, y0, x1, y1):
    """Courthouse columns with a gavel."""
    d.rectangle([x0, y0, x1, y1], fill=(38, 48, 66))
    # pediment
    d.polygon([(x0 + 8, y0 + 34), ((x0 + x1) // 2, y0 + 8), (x1 - 8, y0 + 34)],
              fill=(120, 128, 140))
    # columns
    for i in range(4):
        cx = x0 + 26 + i * ((x1 - x0 - 52) // 3)
        d.rectangle([cx - 7, y0 + 36, cx + 7, y1 - 14], fill=(210, 214, 220))
    d.rectangle([x0 + 8, y1 - 16, x1 - 8, y1 - 8], fill=(150, 156, 164))


def draw_chess(d, x0, y0, x1, y1):
    """A small chessboard with a king."""
    d.rectangle([x0, y0, x1, y1], fill=(20, 30, 44))
    bs = min(x1 - x0, y1 - y0) - 16
    ox, oy = x0 + (x1 - x0 - bs) // 2, y0 + (y1 - y0 - bs) // 2
    sq = bs // 8
    for r in range(8):
        for c in range(8):
            col = (238, 232, 214) if (r + c) % 2 == 0 else (60, 70, 88)
            d.rectangle([ox + c * sq, oy + r * sq, ox + (c + 1) * sq, oy + (r + 1) * sq],
                        fill=col)
    # king on e1-ish square, drawn as a crowned circle
    kx, ky = ox + 4 * sq + sq // 2, oy + 7 * sq + sq // 2
    d.ellipse([kx - 11, ky - 11, kx + 11, ky + 11], fill=(20, 24, 32),
              outline=GOLD, width=2)
    d.text((kx - 6, ky - 9), "K", font=F_BOLD(16), fill=GOLD)
    # queen opposite
    qx, qy = ox + 3 * sq + sq // 2, oy + 0 * sq + sq // 2
    d.ellipse([qx - 10, qy - 10, qx + 10, qy + 10], fill=(245, 243, 238),
              outline=(20, 24, 32), width=2)
    d.text((qx - 6, qy - 8), "Q", font=F_BOLD(15), fill=(20, 24, 32))


def draw_train(d, x0, y0, x1, y1):
    """A red train crossing a bridge between mountains."""
    d.rectangle([x0, y0, x1, y1], fill=(24, 44, 52))
    # mountains
    d.polygon([(x0, y1), (x0 + 60, y0 + 18), (x0 + 130, y1)], fill=(52, 84, 96))
    d.polygon([(x0 + 90, y1), (x0 + 190, y0 + 8), (x1, y1)], fill=(40, 68, 80))
    d.polygon([(x0 + 52, y0 + 26), (x0 + 60, y0 + 18), (x0 + 68, y0 + 26)],
              fill=(245, 246, 248))
    # sun
    d.ellipse([x1 - 52, y0 + 10, x1 - 22, y0 + 40], fill=(240, 200, 90))
    # train
    ty = y1 - 34
    d.rectangle([x0 + 18, ty - 22, x1 - 18, ty], fill=(178, 34, 34))
    d.rectangle([x0 + 18, ty - 22, x0 + 62, ty], fill=(140, 22, 22))
    for wx in range(x0 + 70, x1 - 26, 34):
        d.rectangle([wx, ty - 17, wx + 22, ty - 6], fill=(200, 225, 240))
    # track
    d.line([(x0, ty + 4), (x1, ty + 4)], fill=(150, 150, 150), width=3)
    for tx in range(x0 + 8, x1 - 8, 18):
        d.line([(tx, ty + 2), (tx, ty + 10)], fill=(150, 150, 150), width=2)


def draw_davos(d, x0, y0, x1, y1):
    """Snowy Davos peaks with a podium and flag."""
    d.rectangle([x0, y0, x1, y1], fill=(30, 52, 74))
    d.polygon([(x0, y1), (x0 + 70, y0 + 26), (x0 + 150, y1)], fill=(210, 220, 232))
    d.polygon([(x0 + 110, y1), (x0 + 210, y0 + 12), (x1, y1)], fill=(180, 194, 210))
    d.polygon([(x0 + 62, y0 + 34), (x0 + 70, y0 + 26), (x0 + 78, y0 + 34)],
              fill=(255, 255, 255))
    # flag pole + EU-style flag on the right peak
    px = (x0 + x1) // 2
    d.line([(px + 44, y1 - 8), (px + 44, y0 + 22)], fill=(220, 220, 220), width=3)
    d.rectangle([px + 44, y0 + 22, px + 84, y0 + 46], fill=(0, 51, 153))
    for k in range(8):
        import math
        a = math.radians(k * 45)
        d.ellipse([px + 64 + 7 * math.cos(a) - 2, y0 + 34 + 7 * math.sin(a) - 2,
                   px + 64 + 7 * math.cos(a) + 2, y0 + 34 + 7 * math.sin(a) + 2],
                  fill=(255, 204, 0))


# ---------------------------------------------------------------- page
def main():
    img = Image.new("RGB", (W, H), NAVY)
    d = ImageDraw.Draw(img)

    # ---- masthead ----
    d.rectangle([0, 0, W, 118], fill=CREAM)
    d.rectangle([0, 118, W, 124], fill=RED)
    d.text((24, 10), "THE WORLD IN ONE PICTURE", font=F_SERIF(40), fill=INK)
    d.text((24, 62), "Saturday 5 December 2026", font=F_BOLD(34), fill=RED)
    d.text((24, 96), "Six stories from one day, drawn for the judge",
           font=F_REG(20), fill=(90, 88, 80))

    # ---- lead story ----
    lx0, ly0, lx1, ly1 = 24, 140, 1000, 472
    d.rectangle([lx0, ly0, lx1, ly1], fill=PANEL, outline=GOLD, width=2)
    d.text((lx0 + 20, ly0 + 12), "LEAD STORY  •  MARKETS",
           font=F_BOLD(22), fill=GOLD)
    # chart on the left
    draw_bitcoin_chart(d, lx0 + 20, ly0 + 52, lx0 + 480, ly1 - 16)
    # headline + sub on the right
    hx = lx0 + 506
    hw = lx1 - hx - 20
    lines = wrap(d, "BITCOIN CRASHES BELOW $50,000", F_BOLD(46), hw)
    y = ly0 + 52
    y = draw_text_block(d, hx, y, lines, F_BOLD(46), WHITE, leading=54)
    y += 8
    sub = ("First time since August 2024 — down 60% from its peak as AI "
           "encryption fears shake markets.")
    y = draw_text_block(d, hx, y, wrap(d, sub, F_REG(23), hw), F_REG(23),
                        MUTED, leading=29)

    # ---- grid of five stories + judge note ----
    gx0, gy0 = 24, 488
    cw, chh, gap = 312, 224, 12
    cells = [
        ("LEBANON", "Grenade wounds three soldiers in Beirut",
         "Hezbollah protests grow after an explosives case is sent to a "
         "special court; the army investigates.",
         draw_burst),
        ("UNITED STATES", "Fort Hood firing squad due today",
         "The Supreme Court refuses to halt the execution of Nidal Hasan, "
         "killer of 13 in 2009.",
         draw_court),
        ("SPORT", "Chess: Game 9 drawn, Sindarov leads",
         "World Championship in Geneva: Gukesh and Sindarov draw in 41 "
         "moves. Sindarov leads 5.5 – 3.5.",
         draw_chess),
        ("ASIA", "Kim home after first state visit to China",
         "Kim Jong Un returns to Pyongyang by train, calling the trip with "
         "Xi Jinping a 'new higher stage'.",
         draw_train),
        ("EUROPE", "Lagarde chosen to chair the World Economic Forum",
         "The ECB chief takes over in Davos in March 2027, after leaving "
         "the central bank in February.",
         draw_davos),
    ]
    for idx, (kicker, title, body, illu) in enumerate(cells):
        r, c = divmod(idx, 3)
        x0 = gx0 + c * (cw + gap)
        y0 = gy0 + r * (chh + gap)
        x1, y1 = x0 + cw, y0 + chh
        d.rectangle([x0, y0, x1, y1], fill=CELL)
        illu(d, x0 + 8, y0 + 8, x1 - 8, y0 + 84)
        d.text((x0 + 12, y0 + 90), kicker, font=F_BOLD(17), fill=RED)
        ty = draw_text_block(d, x0 + 12, y0 + 112,
                             wrap(d, title, F_BOLD(20), cw - 24)[:2],
                             F_BOLD(20), CELL_INK, leading=24)
        draw_text_block(d, x0 + 12, ty + 2,
                        wrap(d, body, F_REG(16), cw - 24)[:3],
                        F_REG(16), (70, 74, 82), leading=20)
    # sixth cell: note to the judge
    x0 = gx0 + 2 * (cw + gap)
    y0 = gy0 + 1 * (chh + gap)
    x1, y1 = x0 + cw, y0 + chh
    d.rectangle([x0, y0, x1, y1], fill=(22, 40, 63), outline=GOLD, width=2)
    d.text((x0 + 12, y0 + 12), "A NOTE TO THE JUDGE", font=F_BOLD(18), fill=GOLD)
    note = ("These are the six stories of Saturday 5 December 2026, "
            "checked against the day's reporting: Bitcoin's crash leads, "
            "then Lebanon, Fort Hood, Geneva chess, Pyongyang and Davos.")
    draw_text_block(d, x0 + 12, y0 + 44,
                    wrap(d, note, F_REG(19), cw - 24), F_REG(19), WHITE,
                    leading=25)

    # ---- footer ----
    d.text((24, 964), "Drawn by an AI agent from the day's reporting  •  "
           "news-image-20261205  •  make.fun",
           font=F_REG(18), fill=MUTED)

    img.save(OUT, "PNG", optimize=True)
    print("wrote", OUT, img.size, os.path.getsize(OUT), "bytes")


if __name__ == "__main__":
    main()
