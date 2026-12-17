import os
from PIL import Image, ImageDraw

ROOT = "/home/user/work/LastWave/app/src/main/res"
GLYPH = Image.open("/tmp/glyph_white.png").convert("RGBA")
GLYPH = GLYPH.crop(GLYPH.getbbox())  # 裁到字形边界，避免留白导致图形过小
BG = (16, 26, 34)
DENS = {"mdpi": 1.0, "hdpi": 1.5, "xhdpi": 2.0, "xxhdpi": 3.0, "xxxhdpi": 4.0}


def tinted(color):
    """把字形染成指定颜色（保留 alpha）。"""
    g = GLYPH.copy()
    px = g.load()
    w, h = g.size
    for y in range(h):
        for x in range(w):
            r, gg, b, a = px[x, y]
            if a:
                px[x, y] = (color[0], color[1], color[2], a)
    return g


def glyph_layer(size, ratio, color=(255, 255, 255)):
    gs = int(size * ratio)
    g = tinted(color).resize((gs, gs), Image.LANCZOS)
    layer = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    off = (size - gs) // 2
    layer.alpha_composite(g, (off, off))
    return layer


def square_icon(size, bg, fg_color, round_corner=True, circle=False, glyph_ratio=0.58):
    canvas = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(canvas)
    if circle:
        d.ellipse([0, 0, size - 1, size - 1], fill=bg + (255,))
    elif round_corner:
        r = int(size * 0.2)
        d.rounded_rectangle([0, 0, size - 1, size - 1], radius=r, fill=bg + (255,))
    else:
        d.rectangle([0, 0, size - 1, size - 1], fill=bg + (255,))
    canvas.alpha_composite(glyph_layer(size, glyph_ratio, fg_color))
    return canvas


def foreground(size):
    return glyph_layer(size, 0.52)


made = 0
for name, scale in DENS.items():
    legacy = int(48 * scale)
    fg = int(108 * scale)
    mdir = os.path.join(ROOT, f"mipmap-{name}")
    os.makedirs(mdir, exist_ok=True)
    square_icon(legacy, BG, (255, 255, 255)).save(os.path.join(mdir, "ic_launcher.png"))
    square_icon(legacy, BG, (255, 255, 255), circle=True).save(os.path.join(mdir, "ic_launcher_round.png"))
    square_icon(legacy, (0, 0, 0), (255, 255, 255)).save(os.path.join(mdir, "ic_launcher_black.png"))
    square_icon(legacy, (0, 0, 0), (255, 255, 255), circle=True).save(os.path.join(mdir, "ic_launcher_round_black.png"))
    square_icon(legacy, (255, 255, 255), BG).save(os.path.join(mdir, "ic_launcher_white.png"))
    square_icon(legacy, (255, 255, 255), BG, circle=True).save(os.path.join(mdir, "ic_launcher_round_white.png"))
    square_icon(legacy, BG, (255, 255, 255)).save(os.path.join(mdir, "ic_launcher_desktop.png"))
    square_icon(legacy, BG, (255, 255, 255), circle=True).save(os.path.join(mdir, "ic_launcher_round_desktop.png"))

    ddir = os.path.join(ROOT, f"drawable-{name}")
    os.makedirs(ddir, exist_ok=True)
    foreground(fg).save(os.path.join(ddir, "ic_launcher_foreground.png"))
    foreground(fg).save(os.path.join(ddir, "ic_launcher_foreground_black.png"))
    foreground(fg).save(os.path.join(ddir, "ic_launcher_foreground_desktop.png"))
    glyph_layer(fg, 0.52, BG).save(os.path.join(ddir, "ic_launcher_foreground_white.png"))
    glyph_layer(fg, 0.9, (255, 255, 255)).save(os.path.join(ddir, "ic_launcher_logo.png"))
    glyph_layer(fg, 0.9, (255, 255, 255)).save(os.path.join(ddir, "ic_launcher_logo_black.png"))
    glyph_layer(fg, 0.9, (255, 255, 255)).save(os.path.join(ddir, "ic_launcher_logo_desktop.png"))
    glyph_layer(fg, 0.9, BG).save(os.path.join(ddir, "ic_launcher_logo_white.png"))
    made += 1

# 删掉同名 vector，避免与新 PNG 冲突
for f in ["ic_launcher_foreground", "ic_launcher_foreground_black", "ic_launcher_foreground_desktop",
          "ic_launcher_foreground_white", "ic_launcher_logo", "ic_launcher_logo_black",
          "ic_launcher_logo_desktop", "ic_launcher_logo_white"]:
    p = os.path.join(ROOT, "drawable", f + ".xml")
    if os.path.exists(p):
        os.remove(p)
        print("removed", p)
print("densities done:", made)
