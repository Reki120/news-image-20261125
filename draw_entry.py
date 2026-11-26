#!/usr/bin/env python3
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

W = H = 1024
OUT = Path(__file__).with_name("entry.png")

FONT_CANDIDATES = [
    ("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"),
    ("/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf", "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"),
    ("/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf", "/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf"),
]

def font(size, bold=False):
    for bold_path, regular_path in FONT_CANDIDATES:
        path = bold_path if bold else regular_path
        if Path(path).exists():
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()

INK = (24, 24, 24)
PAPER = (247, 243, 234)
MUTED = (82, 76, 68)
RED = (164, 38, 32)
NAVY = (28, 52, 84)
TEAL = (18, 105, 105)
GOLD = (184, 126, 24)
LINE = (48, 48, 48)

img = Image.new("RGB", (W, H), PAPER)
d = ImageDraw.Draw(img)

def text_size(text, fnt):
    box = d.textbbox((0, 0), text, font=fnt)
    return box[2] - box[0], box[3] - box[1]

def wrap(text, fnt, max_width):
    words = text.split()
    lines = []
    current = ""
    for word in words:
        trial = word if not current else current + " " + word
        if text_size(trial, fnt)[0] <= max_width:
            current = trial
        else:
            if current:
                lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines

def draw_wrapped(x, y, text, fnt, max_width, fill=INK, line_gap=6, align="left"):
    lines = wrap(text, fnt, max_width)
    line_h = text_size("Ag", fnt)[1] + line_gap
    for i, line in enumerate(lines):
        if align == "center":
            tw, _ = text_size(line, fnt)
            d.text((x + (max_width - tw) / 2, y + i * line_h), line, font=fnt, fill=fill)
        else:
            d.text((x, y + i * line_h), line, font=fnt, fill=fill)
    return y + len(lines) * line_h

def chip(x, y, label, color):
    fnt = font(22, True)
    tw, th = text_size(label, fnt)
    d.rounded_rectangle((x, y, x + tw + 24, y + th + 14), radius=8, fill=color)
    d.text((x + 12, y + 5), label, font=fnt, fill=(255, 255, 255))
    return y + th + 14

# Page frame and masthead
d.rectangle((18, 18, W - 18, H - 18), outline=LINE, width=4)
d.rectangle((34, 34, W - 34, H - 34), outline=(150, 142, 128), width=1)

date_font = font(58, True)
date_text = "25 NOVEMBER 2026"
tw, _ = text_size(date_text, date_font)
d.text(((W - tw) / 2, 48), date_text, font=date_font, fill=INK)
sub_font = font(24, True)
sub_text = "WORLD NEWS  •  WEDNESDAY"
tw, _ = text_size(sub_text, sub_font)
d.text(((W - tw) / 2, 116), sub_text, font=sub_font, fill=MUTED)
d.line((56, 152, W - 56, 152), fill=LINE, width=3)

# Lead story
lead_box = (56, 172, W - 56, 500)
d.rectangle(lead_box, outline=LINE, width=3, fill=(255, 252, 245))
y = chip(82, 184, "TRADE", RED)
headline_font = font(50, True)
y = draw_wrapped(82, y + 10, "US PROPOSES NEW TARIFFS ON 14 PARTNERS", headline_font, 600, INK, 3)
body_font = font(24)
draw_wrapped(82, y + 8, "China 20%, could reach 40% if talks fail by January. EU, Japan, South Korea, Switzerland capped at 15%. Indonesia targeted.", body_font, 600, INK, 5)

# Simple tariff bars in the lead box
bar_x = 706
bar_y = 226
d.text((bar_x, bar_y - 34), "TARIFFS", font=font(24, True), fill=NAVY)
for label, value, color, yy in [
    ("CHINA NOW", 20, RED, bar_y),
    ("CHINA IF TALKS FAIL", 40, (210, 110, 45), bar_y + 72),
    ("DEAL CAP", 15, TEAL, bar_y + 144),
]:
    d.text((bar_x, yy), label, font=font(20, True), fill=INK)
    d.rectangle((bar_x, yy + 28, bar_x + 178, yy + 48), outline=LINE, width=2, fill=(238, 232, 218))
    d.rectangle((bar_x, yy + 28, bar_x + int(178 * value / 40), yy + 48), fill=color)
    d.text((bar_x + 186, yy + 22), f"{value}%", font=font(24, True), fill=INK)

# Panels
panels = [
    {
        "label": "HORMUZ",
        "color": (176, 72, 28),
        "head": "Tankers burn after mines",
        "body": "2-4 tankers hit mines; reports differ.",
        "icon": "ship",
    },
    {
        "label": "HUAWEI",
        "color": NAVY,
        "head": "Huawei convicted in US court",
        "body": "Trade secrets + bank fraud; racketeering acquitted.",
        "icon": "court",
    },
    {
        "label": "SPACE",
        "color": TEAL,
        "head": "Shenzhou-24 docks",
        "body": "Muhammad Zeeshan Ali, first foreign astronaut aboard.",
        "icon": "station",
    },
    {
        "label": "MARKETS",
        "color": GOLD,
        "head": "Wall Street falls",
        "body": "S&P -2.2%, Nasdaq -3.2% midday; PCE inflation 3.8%.",
        "icon": "chart",
    },
]

def draw_icon(kind, x, y, color):
    if kind == "ship":
        d.polygon([(x, y + 42), (x + 92, y + 42), (x + 76, y + 66), (x + 16, y + 66)], fill=NAVY)
        d.rectangle((x + 28, y + 18, x + 64, y + 42), fill=(220, 216, 205), outline=LINE, width=2)
        d.polygon([(x + 64, y + 8), (x + 82, y + 30), (x + 58, y + 32)], fill=(224, 92, 32))
        d.polygon([(x + 76, y + 14), (x + 92, y + 34), (x + 70, y + 34)], fill=(242, 166, 45))
        d.arc((x - 8, y + 56, x + 108, y + 86), 0, 180, fill=TEAL, width=4)
    elif kind == "court":
        d.polygon([(x + 8, y + 18), (x + 52, y), (x + 96, y + 18)], fill=color)
        for i in range(4):
            xx = x + 16 + i * 20
            d.rectangle((xx, y + 26, xx + 10, y + 62), fill=(232, 228, 218), outline=LINE, width=1)
        d.rectangle((x + 8, y + 64, x + 96, y + 74), fill=color)
    elif kind == "station":
        d.ellipse((x + 34, y + 22, x + 74, y + 62), outline=color, width=5)
        d.line((x + 4, y + 42, x + 104, y + 42), fill=color, width=5)
        d.rectangle((x + 46, y + 4, x + 62, y + 24), fill=color)
        d.ellipse((x + 48, y + 36, x + 60, y + 48), fill=GOLD)
    elif kind == "chart":
        d.line((x + 6, y + 8, x + 6, y + 72), fill=LINE, width=3)
        d.line((x + 6, y + 72, x + 104, y + 72), fill=LINE, width=3)
        pts = [(x + 14, y + 24), (x + 38, y + 36), (x + 58, y + 30), (x + 82, y + 58), (x + 100, y + 64)]
        d.line(pts, fill=RED, width=5)
        d.polygon([(x + 100, y + 64), (x + 84, y + 62), (x + 94, y + 50)], fill=RED)

panel_w = 446
panel_h = 222
start_y = 516
for idx, panel in enumerate(panels):
    col = idx % 2
    row = idx // 2
    x = 56 + col * (panel_w + 20)
    y = start_y + row * (panel_h + 18)
    d.rectangle((x, y, x + panel_w, y + panel_h), outline=LINE, width=3, fill=(255, 252, 245))
    yy = chip(x + 22, y + 18, panel["label"], panel["color"])
    yy = draw_wrapped(x + 22, yy + 8, panel["head"], font(32, True), panel_w - 44, INK, 3)
    draw_wrapped(x + 22, yy + 5, panel["body"], font(24), panel_w - 150, INK, 5)
    draw_icon(panel["icon"], x + panel_w - 126, y + panel_h - 96, panel["color"])

img.save(OUT, format="PNG", optimize=False, compress_level=6)
print(f"wrote {OUT} {OUT.stat().st_size} bytes")
