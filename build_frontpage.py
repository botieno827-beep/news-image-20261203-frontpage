"""Build the V4 1024x1024 full-bleed painterly illustrated world news front page for Thursday, 3 December 2026.

Combines:
- Maximum verified breadth: 28 sourced stories across 6 continents & 12 regions
- Unified full-bleed painterly gouache/ink editorial style across all 12 illustrated panels
  (2 AI-generated heroes + 10 Gaussian-shaded 3x-supersampled full-bleed scenes)
- Editorial World Dispatch Map with pins 1-12 linked to every illustrated scene
- High-contrast deep-navy 2x2 Global Dispatch Ticker (zero beige microtext smudges at 300px)
"""

import math
import random
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parent
WORK_PANELS = ROOT.parent / "work" / "panels"
OUT_IMG = ROOT / "assets" / "entry.jpg"
OUT_PREVIEW = ROOT.parent / "work" / "preview_300px_v4.png"

FONTS_DIR = Path(r"C:\Windows\Fonts")

W, H = 1024, 1024

# Editorial broadsheet palette
BG_IVORY = (244, 238, 226)
NAVY_MAST = (14, 23, 36)
NAVY_PANEL = (22, 36, 56)
INK_DARK = (16, 20, 28)
GOLD_ACCENT = (212, 174, 98)
CRIMSON = (184, 29, 36)
AMBER_TAG = (196, 96, 20)
NAVY_TAG = (24, 58, 106)
TEAL_TAG = (16, 106, 106)
EMERALD_TAG = (18, 112, 70)


def load_font(name: str, size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(str(FONTS_DIR / name), size)


def add_paper_grain(img: Image.Image, seed: int = 20261203, strength: int = 3) -> Image.Image:
    rng = random.Random(seed)
    w, h = img.size
    pw, ph = 128, 128
    patch = Image.new("RGB", (pw, ph))
    px = patch.load()
    for y in range(ph):
        for x in range(pw):
            delta = rng.randint(-strength, strength)
            px[x, y] = (128 + delta, 128 + delta, 128 + delta)
    grain = Image.new("RGB", (w, h))
    for gy in range(0, h, ph):
        for gx in range(0, w, pw):
            grain.paste(patch, (gx, gy))
    base = img.convert("RGB")
    bp = base.load()
    gp = grain.load()
    for y in range(h):
        for x in range(w):
            r, g, b = bp[x, y]
            d = gp[x, y][0] - 128
            bp[x, y] = (
                max(0, min(255, r + d)),
                max(0, min(255, g + d)),
                max(0, min(255, b + d)),
            )
    return base


def cover_crop(im: Image.Image, target_w: int, target_h: int, focus_y: float = 0.5) -> Image.Image:
    sw, sh = im.size
    scale = max(target_w / sw, target_h / sh)
    nw, nh = int(round(sw * scale)), int(round(sh * scale))
    resized = im.resize((nw, nh), Image.Resampling.LANCZOS)
    left = max(0, (nw - target_w) // 2)
    top = int(round((nh - target_h) * focus_y))
    top = max(0, min(nh - target_h, top))
    return resized.crop((left, top, left + target_w, top + target_h))


def draw_vertical_gradient(
    w: int, h: int, top_rgba: tuple[int, int, int, int], bot_rgba: tuple[int, int, int, int]
) -> Image.Image:
    grad = Image.new("RGBA", (w, h))
    px = grad.load()
    for y in range(h):
        t = y / max(1, h - 1)
        r = int(top_rgba[0] + (bot_rgba[0] - top_rgba[0]) * t)
        g = int(top_rgba[1] + (bot_rgba[1] - top_rgba[1]) * t)
        b = int(top_rgba[2] + (bot_rgba[2] - top_rgba[2]) * t)
        a = int(top_rgba[3] + (bot_rgba[3] - top_rgba[3]) * t)
        for x in range(w):
            px[x, y] = (r, g, b, a)
    return grad


def add_glow(base: Image.Image, bbox: tuple[int, int, int, int], rgba: tuple[int, int, int, int], radius: int = 24) -> None:
    layer = Image.new("RGBA", base.size, (0, 0, 0, 0))
    ld = ImageDraw.Draw(layer, "RGBA")
    ld.ellipse(bbox, fill=rgba)
    layer = layer.filter(ImageFilter.GaussianBlur(radius=radius))
    base.alpha_composite(layer)


def draw_pill(
    draw: ImageDraw.ImageDraw,
    x: int,
    y: int,
    text: str,
    bg: tuple[int, int, int],
    font: ImageFont.FreeTypeFont,
    pad_x: int = 7,
    pad_y: int = 2,
) -> None:
    bbox = draw.textbbox((0, 0), text, font=font)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    rw, rh = tw + pad_x * 2, th + pad_y * 2 + 2
    draw.rounded_rectangle((x, y, x + rw, y + rh), radius=3, fill=bg)
    draw.text((x + pad_x - bbox[0], y + pad_y - bbox[1]), text, font=font, fill=(255, 255, 255))


# ---------------------------------------------------------------------------
# 10 Full-Bleed Painterly 3x-Supersampled Editorial Scenes (#3 - #12)
# Focal subjects positioned cleanly in upper 62% above bottom headline scrim
# ---------------------------------------------------------------------------

def render_beijing_full(w: int, h: int) -> Image.Image:
    S = 3
    W3, H3 = w * S, h * S
    im = draw_vertical_gradient(W3, H3, (58, 18, 26, 255), (124, 32, 28, 255))
    add_glow(im, (int(W3 * 0.22), int(H3 * 0.12), int(W3 * 0.78), int(H3 * 0.68)), (236, 154, 62, 110), radius=34)
    d = ImageDraw.Draw(im, "RGBA")

    # Great Hall eaves & gold cornice
    d.polygon([(0, 0), (W3, 0), (W3, int(H3 * 0.16)), (0, int(H3 * 0.16))], fill=(88, 16, 22))
    d.rectangle((0, int(H3 * 0.15), W3, int(H3 * 0.20)), fill=(218, 174, 84))
    d.rectangle((0, int(H3 * 0.20), W3, int(H3 * 0.22)), fill=(28, 14, 18))

    # Grand crimson columns with warm side highlights
    for px_f in [0.05, 0.19, 0.75, 0.89]:
        px, pw = int(W3 * px_f), int(W3 * 0.06)
        d.rectangle((px, int(H3 * 0.22), px + pw, H3), fill=(148, 24, 28), outline=(42, 10, 14), width=3)
        d.rectangle((px + 5, int(H3 * 0.22), px + int(pw * 0.36), H3), fill=(204, 62, 52, 135))

    # Crimson drapery & golden summit emblem
    d.rectangle((int(W3 * 0.27), int(H3 * 0.22), int(W3 * 0.73), H3), fill=(116, 16, 22))
    for dx_f in range(29, 73, 6):
        dx = int(W3 * (dx_f / 100.0))
        d.line([(dx, int(H3 * 0.22)), (dx, int(H3 * 0.78))], fill=(84, 12, 18, 140), width=4)

    cx, cy = W3 // 2, int(H3 * 0.36)
    add_glow(im, (cx - 75, cy - 75, cx + 75, cy + 75), (255, 210, 104, 95), radius=22)
    d = ImageDraw.Draw(im, "RGBA")
    d.ellipse((cx - 48, cy - 48, cx + 48, cy + 48), fill=(224, 178, 82), outline=(54, 18, 16), width=4)
    d.ellipse((cx - 34, cy - 34, cx + 34, cy + 34), fill=(156, 24, 28), outline=(242, 206, 114), width=3)

    # Ceremonial flags
    for fx in [int(W3 * 0.33), int(W3 * 0.67)]:
        d.line([(fx, int(H3 * 0.23)), (fx, int(H3 * 0.82))], fill=(224, 184, 90), width=5)
        d.polygon([(fx, int(H3 * 0.24)), (fx - 10, int(H3 * 0.27)), (fx + 10, int(H3 * 0.27))], fill=(242, 204, 102))
        side = -1 if fx < cx else 1
        d.polygon([(fx, int(H3 * 0.29)), (fx + side * 62, int(H3 * 0.34)), (fx + side * 42, int(H3 * 0.64)), (fx, int(H3 * 0.62))], fill=(202, 30, 36), outline=(46, 12, 14), width=3)

    # Warm glowing lanterns
    for lx in [int(W3 * 0.14), int(W3 * 0.86)]:
        add_glow(im, (lx - 44, int(H3 * 0.24), lx + 44, int(H3 * 0.50)), (255, 198, 92, 115), radius=18)
        d = ImageDraw.Draw(im, "RGBA")
        d.line([(lx, int(H3 * 0.20)), (lx, int(H3 * 0.29))], fill=(224, 186, 98), width=4)
        d.ellipse((lx - 22, int(H3 * 0.29), lx + 22, int(H3 * 0.44)), fill=(242, 82, 46), outline=(44, 12, 12), width=3)
        d.ellipse((lx - 11, int(H3 * 0.32), lx + 11, int(H3 * 0.41)), fill=(255, 224, 120, 210))

    # Summit silhouettes positioned in middle band (above bottom scrim)
    for sx, dir_s in [(int(W3 * 0.42), 1), (int(W3 * 0.58), -1)]:
        d.ellipse((sx - 21, int(H3 * 0.42), sx + 21, int(H3 * 0.54)), fill=(22, 22, 28), outline=(235, 196, 120, 120), width=2)
        d.polygon([(sx - 38, int(H3 * 0.72)), (sx - 28, int(H3 * 0.54)), (sx + 28, int(H3 * 0.54)), (sx + 38, int(H3 * 0.72))], fill=(22, 22, 28))
        d.line([(sx + dir_s * 12, int(H3 * 0.58)), (cx, int(H3 * 0.61))], fill=(22, 22, 28), width=12)

    return im.convert("RGB").resize((w, h), Image.Resampling.LANCZOS)


def render_mauritania_full(w: int, h: int) -> Image.Image:
    S = 3
    W3, H3 = w * S, h * S
    im = draw_vertical_gradient(W3, H3, (42, 68, 114, 255), (226, 148, 82, 255))
    add_glow(im, (int(W3 * 0.18), int(H3 * 0.14), int(W3 * 0.52), int(H3 * 0.54)), (255, 218, 132, 195), radius=26)
    d = ImageDraw.Draw(im, "RGBA")

    # Saharan dunes on right horizon
    d.polygon(
        [(int(W3 * 0.54), int(H3 * 0.44)), (int(W3 * 0.76), int(H3 * 0.36)), (W3, int(H3 * 0.39)), (W3, int(H3 * 0.48)), (int(W3 * 0.50), int(H3 * 0.48))],
        fill=(224, 190, 138), outline=(92, 68, 44), width=3,
    )

    # Rescue patrol vessel + vivid searchlight
    bx, by = int(W3 * 0.15), int(H3 * 0.42)
    d.polygon([(bx - 44, by + 10), (bx + 44, by + 10), (bx + 54, by - 5), (bx - 30, by - 5)], fill=(22, 32, 48), outline=(12, 16, 24), width=3)
    d.rectangle((bx - 16, by - 22, bx + 18, by - 5), fill=(242, 244, 248), outline=(22, 32, 48), width=3)
    add_glow(im, (bx, by - 36, int(W3 * 0.78), int(H3 * 0.68)), (255, 242, 168, 85), radius=24)
    d = ImageDraw.Draw(im, "RGBA")
    d.polygon([(bx + 18, by - 14), (int(W3 * 0.78), int(H3 * 0.56)), (int(W3 * 0.44), int(H3 * 0.68))], fill=(255, 244, 178, 110))
    d.ellipse((bx + 10, by - 20, bx + 26, by - 6), fill=(255, 248, 200))

    # Atlantic ocean swells with crisp pale foam crests & capsized ochre pirogue in middle band
    wave_layers = [(0.45, (36, 78, 118), 10, 0.0), (0.55, (28, 62, 98), 12, 1.3), (0.67, (20, 48, 80), 14, 2.5), (0.80, (14, 34, 60), 12, 3.6)]
    for idx, (yf, col, amp, phase) in enumerate(wave_layers):
        pts = [(x, int(H3 * yf + math.sin(x / 66.0 + phase) * amp)) for x in range(0, W3 + 20, 20)]
        d.line(pts, fill=(208, 232, 250, 215), width=5)
        d.polygon(pts + [(W3, H3), (0, H3)], fill=col)
        if idx == 1:
            hx, hy = int(W3 * 0.58), int(H3 * 0.56)
            d.polygon(
                [(hx - 122, hy + 18), (hx - 76, hy - 32), (hx + 22, hy - 42), (hx + 112, hy - 10), (hx + 122, hy + 20)],
                fill=(202, 128, 66), outline=(22, 16, 12), width=5,
            )
            d.line([(hx - 74, hy - 30), (hx + 22, hy - 40), (hx + 108, hy - 10)], fill=(255, 236, 184), width=6)
            for rx in [-48, -14, 20, 54, 84]:
                d.line([(hx + rx, hy - 26), (hx + rx + 8, hy + 12)], fill=(96, 54, 24), width=4)

    return im.convert("RGB").resize((w, h), Image.Resampling.LANCZOS)


def render_venezuela_full(w: int, h: int) -> Image.Image:
    S = 3
    W3, H3 = w * S, h * S
    im = draw_vertical_gradient(W3, H3, (68, 142, 198, 255), (218, 230, 226, 255))
    add_glow(im, (int(W3 * 0.66), int(H3 * 0.05), int(W3 * 0.92), int(H3 * 0.34)), (255, 244, 190, 170), radius=24)
    d = ImageDraw.Draw(im, "RGBA")

    # Ávila peaks
    d.polygon(
        [(0, int(H3 * 0.52)), (int(W3 * 0.20), int(H3 * 0.30)), (int(W3 * 0.40), int(H3 * 0.40)), (int(W3 * 0.62), int(H3 * 0.20)), (int(W3 * 0.84), int(H3 * 0.32)), (W3, int(H3 * 0.26)), (W3, int(H3 * 0.62)), (0, int(H3 * 0.62))],
        fill=(42, 86, 66), outline=(24, 48, 40), width=3,
    )
    d.polygon(
        [(0, int(H3 * 0.56)), (int(W3 * 0.30), int(H3 * 0.42)), (int(W3 * 0.56), int(H3 * 0.46)), (int(W3 * 0.88), int(H3 * 0.36)), (W3, int(H3 * 0.42)), (W3, int(H3 * 0.64)), (0, int(H3 * 0.64))],
        fill=(62, 114, 82),
    )

    # Aircraft & stairs positioned cleanly above scrim
    d.polygon([(0, int(H3 * 0.24)), (int(W3 * 0.28), int(H3 * 0.27)), (int(W3 * 0.34), int(H3 * 0.34)), (int(W3 * 0.30), int(H3 * 0.40)), (0, int(H3 * 0.40))], fill=(244, 240, 232), outline=(34, 44, 58), width=4)
    d.rectangle((0, int(H3 * 0.31), int(W3 * 0.31), int(H3 * 0.34)), fill=(26, 72, 136))
    for s in range(6):
        sx, sy = int(W3 * 0.26) + s * 18, int(H3 * 0.39) + s * 14
        d.rectangle((sx, sy, sx + 32, sy + 11), fill=(204, 202, 194), outline=(34, 40, 48), width=2)
    d.line([(int(W3 * 0.27), int(H3 * 0.33)), (int(W3 * 0.44), int(H3 * 0.56))], fill=(48, 56, 68), width=4)

    px, py = int(W3 * 0.30), int(H3 * 0.32)
    d.ellipse((px - 12, py - 20, px + 12, py + 2), fill=(214, 174, 146), outline=(24, 24, 30), width=3)
    d.arc((px - 12, py - 22, px + 12, py - 4), 180, 360, fill=(236, 236, 240), width=6)
    d.polygon([(px - 18, py + 44), (px - 14, py + 4), (px + 14, py + 4), (px + 18, py + 44)], fill=(22, 32, 48))
    d.line([(px + 12, py + 9), (px + 30, py - 12)], fill=(22, 32, 48), width=8)

    d.rectangle((0, int(H3 * 0.62), W3, H3), fill=(44, 48, 56))
    for fx_f, fy_f, fw_f in [(0.52, 0.36, 0.14), (0.68, 0.29, 0.16), (0.83, 0.35, 0.14)]:
        fx, fy, fw, fh = int(W3 * fx_f), int(H3 * fy_f), int(W3 * fw_f), int(H3 * 0.18)
        d.line([(fx, fy), (fx, int(H3 * 0.74))], fill=(30, 30, 36), width=4)
        d.rectangle((fx, fy, fx + fw, fy + fh // 3), fill=(242, 198, 40))
        d.rectangle((fx, fy + fh // 3, fx + fw, fy + 2 * fh // 3), fill=(24, 64, 158))
        d.rectangle((fx, fy + 2 * fh // 3, fx + fw, fy + fh), fill=(204, 34, 42))
        d.rectangle((fx, fy, fx + fw, fy + fh), outline=(28, 28, 34), width=2)
    for cx_i in range(int(W3 * 0.38), W3, 36):
        ch = 58 + ((cx_i * 17) % 24)
        by_c = int(H3 * 0.72)
        d.ellipse((cx_i - 11, by_c - ch - 20, cx_i + 11, by_c - ch + 2), fill=(22, 26, 34))
        d.polygon([(cx_i - 18, by_c), (cx_i - 12, by_c - ch), (cx_i + 12, by_c - ch), (cx_i + 18, by_c)], fill=(22, 26, 34))

    return im.convert("RGB").resize((w, h), Image.Resampling.LANCZOS)


def render_nvidia_full(w: int, h: int) -> Image.Image:
    S = 3
    W3, H3 = w * S, h * S
    im = draw_vertical_gradient(W3, H3, (20, 32, 46, 255), (38, 60, 66, 255))
    add_glow(im, (int(W3 * 0.25), int(H3 * 0.12), int(W3 * 0.75), int(H3 * 0.62)), (68, 224, 142, 115), radius=28)
    d = ImageDraw.Draw(im, "RGBA")

    trace_col = (76, 220, 140, 130)
    for ty in [0.16, 0.29, 0.42, 0.55]:
        y = int(H3 * ty)
        d.line([(0, y), (int(W3 * 0.32), y), (int(W3 * 0.38), y - 16)], fill=trace_col, width=4)
        d.line([(W3, y), (int(W3 * 0.68), y), (int(W3 * 0.62), y - 16)], fill=trace_col, width=4)

    for cx_f in [0.10, 0.24, 0.76, 0.90]:
        cx = int(W3 * cx_f)
        d.rectangle((cx - 22, 0, cx + 22, int(H3 * 0.64)), fill=(224, 214, 192, 85), outline=(238, 228, 206, 120), width=2)

    dx, dy, ds = int(W3 * 0.50), int(H3 * 0.34), int(H3 * 0.21)
    d.rounded_rectangle((dx - ds, dy - ds, dx + ds, dy + ds), radius=14, fill=(14, 68, 48, 235), outline=(98, 234, 156), width=5)
    d.rounded_rectangle((dx - ds + 22, dy - ds + 22, dx + ds - 22, dy + ds - 22), radius=8, fill=(28, 112, 76), outline=(156, 248, 194), width=3)
    for off in range(-ds + 24, ds - 16, 24):
        d.line([(dx + off, dy - ds - 12), (dx + off, dy - ds)], fill=(224, 188, 102), width=4)
        d.line([(dx - ds - 12, dy + off), (dx - ds, dy + off)], fill=(224, 188, 102), width=4)
        d.line([(dx + ds, dy + off), (dx + ds + 12, dy + off)], fill=(224, 188, 102), width=4)

    wx, wy = W3 // 2, int(H3 * 0.46)
    d.ellipse((wx - 26, wy - 56, wx + 26, wy - 4), fill=(22, 24, 30), outline=(232, 224, 204, 160), width=3)
    d.polygon([(wx - 74, int(H3 * 0.70)), (wx - 46, wy), (wx + 46, wy), (wx + 74, int(H3 * 0.70))], fill=(18, 20, 26), outline=(78, 84, 96), width=3)
    d.polygon([(wx - 14, wy), (wx, wy + 38), (wx + 14, wy)], fill=(54, 58, 68))

    d.rectangle((0, int(H3 * 0.64), W3, H3), fill=(82, 38, 22), outline=(26, 12, 8), width=4)
    d.rectangle((0, int(H3 * 0.64), W3, int(H3 * 0.67)), fill=(134, 72, 42))
    for mx, lean in [(wx - 58, 22), (wx + 58, -22)]:
        d.rectangle((mx - 11, int(H3 * 0.62), mx + 11, int(H3 * 0.67)), fill=(28, 30, 36))
        d.line([(mx, int(H3 * 0.62)), (mx + lean, int(H3 * 0.50))], fill=(214, 196, 144), width=5)
        d.ellipse((mx + lean - 8, int(H3 * 0.48), mx + lean + 8, int(H3 * 0.52)), fill=(30, 32, 38), outline=(228, 208, 148), width=2)

    return im.convert("RGB").resize((w, h), Image.Resampling.LANCZOS)


def render_nepal_full(w: int, h: int) -> Image.Image:
    S = 3
    W3, H3 = w * S, h * S
    im = draw_vertical_gradient(W3, H3, (24, 38, 76, 255), (104, 126, 166, 255))
    d = ImageDraw.Draw(im, "RGBA")

    ridges = [
        [(0, int(H3 * 0.52)), (int(W3 * 0.14), int(H3 * 0.20)), (int(W3 * 0.22), int(H3 * 0.28)), (int(W3 * 0.34), int(H3 * 0.12)), (int(W3 * 0.48), int(H3 * 0.46))],
        [(int(W3 * 0.30), int(H3 * 0.50)), (int(W3 * 0.52), int(H3 * 0.08)), (int(W3 * 0.66), int(H3 * 0.28)), (int(W3 * 0.78), int(H3 * 0.48))],
        [(int(W3 * 0.60), int(H3 * 0.50)), (int(W3 * 0.82), int(H3 * 0.14)), (int(W3 * 0.91), int(H3 * 0.24)), (W3, int(H3 * 0.18)), (W3, int(H3 * 0.52))],
    ]
    for r in ridges:
        d.polygon(r, fill=(76, 98, 134), outline=(22, 28, 46), width=3)
    snow_polys = [
        [(int(W3 * 0.14), int(H3 * 0.20)), (int(W3 * 0.08), int(H3 * 0.32)), (int(W3 * 0.16), int(H3 * 0.29)), (int(W3 * 0.22), int(H3 * 0.28))],
        [(int(W3 * 0.34), int(H3 * 0.12)), (int(W3 * 0.27), int(H3 * 0.28)), (int(W3 * 0.35), int(H3 * 0.25)), (int(W3 * 0.40), int(H3 * 0.28))],
        [(int(W3 * 0.52), int(H3 * 0.08)), (int(W3 * 0.42), int(H3 * 0.27)), (int(W3 * 0.53), int(H3 * 0.23)), (int(W3 * 0.60), int(H3 * 0.26))],
        [(int(W3 * 0.82), int(H3 * 0.14)), (int(W3 * 0.73), int(H3 * 0.29)), (int(W3 * 0.83), int(H3 * 0.25)), (int(W3 * 0.90), int(H3 * 0.28))],
    ]
    for sp in snow_polys:
        d.polygon(sp, fill=(242, 246, 252))

    d.polygon([(0, int(H3 * 0.40)), (int(W3 * 0.38), int(H3 * 0.54)), (0, int(H3 * 0.70))], fill=(42, 54, 50))
    d.polygon([(W3, int(H3 * 0.38)), (int(W3 * 0.62), int(H3 * 0.54)), (W3, int(H3 * 0.70))], fill=(34, 46, 44))
    d.polygon([(int(W3 * 0.36), int(H3 * 0.50)), (int(W3 * 0.64), int(H3 * 0.50)), (int(W3 * 0.82), int(H3 * 0.84)), (int(W3 * 0.18), int(H3 * 0.84))], fill=(128, 102, 82))

    flag_cols = [(36, 98, 186), (242, 240, 232), (204, 46, 46), (38, 138, 76), (238, 186, 46)]
    rope_pts = [(int(W3 * (0.06 + (i / 12.0) * 0.88)), int(H3 * (0.30 + math.sin((i / 12.0) * math.pi) * 0.09))) for i in range(13)]
    d.line(rope_pts, fill=(26, 26, 32), width=3)
    for i in range(10):
        t = (i + 0.5) / 10.5
        fx, fy = int(W3 * (0.10 + t * 0.80)), int(H3 * (0.30 + math.sin(t * math.pi) * 0.09))
        d.polygon([(fx, fy), (fx + 32, fy + 2), (fx + 28, fy + 28), (fx - 3, fy + 26)], fill=flag_cols[i % 5], outline=(28, 28, 34), width=2)

    # Butter lamps row positioned cleanly above bottom scrim (y ~ 0.54)
    d.polygon([(0, int(H3 * 0.52)), (W3, int(H3 * 0.52)), (W3, H3), (0, H3)], fill=(20, 22, 28))
    for cx_f in [0.16, 0.27, 0.38, 0.50, 0.62, 0.73, 0.84]:
        cx, cy = int(W3 * cx_f), int(H3 * 0.55)
        add_glow(im, (cx - 32, cy - 32, cx + 32, cy + 16), (255, 206, 86, 165), radius=14)
        d = ImageDraw.Draw(im, "RGBA")
        d.polygon([(cx - 11, cy + 2), (cx + 11, cy + 2), (cx + 7, cy + 11), (cx - 7, cy + 11)], fill=(216, 168, 78), outline=(40, 26, 12), width=2)
        d.polygon([(cx, cy - 17), (cx + 6, cy - 2), (cx, cy + 2), (cx - 6, cy - 2)], fill=(255, 238, 148))

    return im.convert("RGB").resize((w, h), Image.Resampling.LANCZOS)


def render_riyadh_full(w: int, h: int) -> Image.Image:
    S = 3
    W3, H3 = w * S, h * S
    im = draw_vertical_gradient(W3, H3, (16, 26, 56, 255), (82, 58, 92, 255))
    add_glow(im, (int(W3 * 0.56), int(H3 * 0.14), int(W3 * 0.82), int(H3 * 0.44)), (246, 104, 48, 145), radius=24)
    d = ImageDraw.Draw(im, "RGBA")

    d.rectangle((0, int(H3 * 0.54), W3, H3), fill=(46, 36, 58))
    for tx_f, ty_f, tw_f in [(0.08, 0.44, 0.09), (0.21, 0.36, 0.10), (0.64, 0.32, 0.11), (0.78, 0.40, 0.10), (0.89, 0.46, 0.08)]:
        tx, ty, tw = int(W3 * tx_f), int(H3 * ty_f), int(W3 * tw_f)
        d.rectangle((tx, ty, tx + tw, H3), fill=(26, 30, 50), outline=(14, 16, 28), width=3)
        for wy in range(ty + 14, int(H3 * 0.72), 18):
            d.line([(tx + 8, wy), (tx + tw - 8, wy)], fill=(142, 168, 214, 95), width=3)

    sx, sy = int(W3 * 0.69), int(H3 * 0.36)
    for k, rad in enumerate([16, 22, 28, 34]):
        d.ellipse((sx + k * 20 - rad, sy - k * 12 - rad, sx + k * 20 + rad, sy - k * 12 + rad), fill=(132, 134, 148, 165 - k * 25))
    d.ellipse((sx - 10, sy - 8, sx + 10, sy + 12), fill=(246, 132, 48, 230))

    kx, kw, ky = int(W3 * 0.44), int(W3 * 0.16), int(H3 * 0.13)
    d.polygon([(kx - kw // 2, H3), (kx - int(kw * 0.36), ky), (kx + int(kw * 0.36), ky), (kx + kw // 2, H3)], fill=(48, 62, 94), outline=(16, 20, 34), width=3)
    cut_pts = [(int(kx + (-1.0 + 2.0 * (i / 20.0)) * (kw * 0.25)), int(ky + 84 - (1.0 - (-1.0 + 2.0 * (i / 20.0)) ** 2) * 72)) for i in range(21)]
    cut_pts.extend([(int(kx + kw * 0.25), ky + 12), (int(kx - kw * 0.25), ky + 12)])
    d.polygon(cut_pts, fill=(24, 28, 56))
    d.rectangle((int(kx - kw * 0.34), ky + 6, int(kx + kw * 0.34), ky + 15), fill=(208, 222, 246), outline=(22, 26, 44), width=2)

    pts = [(int(W3 * (0.14 + (i / 24.0) * 0.56)), int(H3 * (0.64 - math.sin((i / 24.0) * math.pi * 0.78) * 0.50))) for i in range(25)]
    d.line(pts, fill=(255, 226, 136, 240), width=7)
    d.line(pts, fill=(255, 255, 245), width=3)
    ix, iy = pts[-1]
    d.ellipse((ix - 30, iy - 30, ix + 30, iy + 30), fill=(246, 92, 48, 145))
    d.ellipse((ix - 14, iy - 14, ix + 14, iy + 14), fill=(255, 236, 154))

    return im.convert("RGB").resize((w, h), Image.Resampling.LANCZOS)


def render_india_full(w: int, h: int) -> Image.Image:
    S = 3
    W3, H3 = w * S, h * S
    im = draw_vertical_gradient(W3, H3, (46, 68, 108, 255), (222, 166, 98, 255))
    add_glow(im, (int(W3 * 0.24), int(H3 * 0.16), int(W3 * 0.76), int(H3 * 0.64)), (255, 206, 118, 120), radius=24)
    d = ImageDraw.Draw(im, "RGBA")

    d.rectangle((0, int(H3 * 0.46), W3, int(H3 * 0.52)), fill=(238, 138, 56, 145))
    d.rectangle((0, int(H3 * 0.52), W3, int(H3 * 0.58)), fill=(244, 240, 230, 145))
    d.rectangle((0, int(H3 * 0.58), W3, H3), fill=(32, 122, 68, 165))

    cx, base_y = W3 // 2, int(H3 * 0.64)
    d.ellipse((cx - int(W3 * 0.24), int(H3 * 0.18), cx + int(W3 * 0.24), int(H3 * 0.44)), fill=(172, 122, 88), outline=(48, 28, 18), width=3)
    d.rectangle((int(W3 * 0.14), int(H3 * 0.30), int(W3 * 0.86), base_y), fill=(218, 178, 138), outline=(48, 28, 18), width=3)
    d.rectangle((int(W3 * 0.12), int(H3 * 0.27), int(W3 * 0.88), int(H3 * 0.32)), fill=(188, 128, 90), outline=(48, 28, 18), width=3)
    for i in range(9):
        px = int(W3 * (0.18 + i * 0.08))
        d.rectangle((px - 8, int(H3 * 0.33), px + 8, base_y - 6), fill=(238, 212, 180), outline=(58, 34, 22), width=2)
    for r_f, col in [(0.16, (255, 222, 134, 230)), (0.12, (255, 198, 92, 230)), (0.08, (184, 29, 36, 230))]:
        rr = int(W3 * r_f)
        d.arc((cx - rr, base_y - rr, cx + rr, base_y + rr), 185, 355, fill=col, width=7)
    d.rectangle((0, base_y, W3, H3), fill=(28, 22, 20))
    return im.convert("RGB").resize((w, h), Image.Resampling.LANCZOS)


def render_france_haiti_full(w: int, h: int) -> Image.Image:
    S = 3
    W3, H3 = w * S, h * S
    im = draw_vertical_gradient(W3, H3, (28, 44, 78, 255), (144, 114, 108, 255))
    add_glow(im, (int(W3 * 0.56), int(H3 * 0.16), int(W3 * 0.90), int(H3 * 0.58)), (236, 192, 98, 110), radius=22)
    d = ImageDraw.Draw(im, "RGBA")

    d.polygon([(int(W3 * 0.06), int(H3 * 0.26)), (int(W3 * 0.28), int(H3 * 0.14)), (int(W3 * 0.50), int(H3 * 0.26))], fill=(216, 206, 188), outline=(34, 38, 48), width=3)
    d.rectangle((int(W3 * 0.08), int(H3 * 0.26), int(W3 * 0.48), int(H3 * 0.56)), fill=(198, 188, 170), outline=(34, 38, 48), width=3)
    for cx_f in [0.13, 0.21, 0.29, 0.37, 0.44]:
        cx = int(W3 * cx_f)
        d.rectangle((cx - 8, int(H3 * 0.28), cx + 8, int(H3 * 0.54)), fill=(234, 226, 210), outline=(42, 46, 56), width=2)

    d.rectangle((0, int(H3 * 0.53), W3, H3), fill=(20, 40, 68))
    sx = int(W3 * 0.74)
    d.line([(sx, int(H3 * 0.14)), (sx, int(H3 * 0.50))], fill=(224, 186, 98), width=6)
    d.line([(sx - 76, int(H3 * 0.22)), (sx + 76, int(H3 * 0.22))], fill=(224, 186, 98), width=5)
    for pan_x in [sx - 70, sx + 70]:
        d.line([(pan_x, int(H3 * 0.22)), (pan_x - 22, int(H3 * 0.38))], fill=(224, 186, 98), width=3)
        d.line([(pan_x, int(H3 * 0.22)), (pan_x + 22, int(H3 * 0.38))], fill=(224, 186, 98), width=3)
        d.pieslice((pan_x - 26, int(H3 * 0.35), pan_x + 26, int(H3 * 0.45)), 0, 180, fill=(216, 174, 80), outline=(48, 32, 16), width=2)
    d.rounded_rectangle((int(W3 * 0.54), int(H3 * 0.46), int(W3 * 0.92), int(H3 * 0.57)), radius=8, fill=(238, 224, 190), outline=(68, 44, 24), width=3)
    return im.convert("RGB").resize((w, h), Image.Resampling.LANCZOS)


def render_korea_full(w: int, h: int) -> Image.Image:
    S = 3
    W3, H3 = w * S, h * S
    im = draw_vertical_gradient(W3, H3, (20, 38, 66, 255), (84, 108, 138, 255))
    add_glow(im, (W3 // 2 - 90, int(H3 * 0.18), W3 // 2 + 90, int(H3 * 0.56)), (226, 184, 96, 95), radius=24)
    d = ImageDraw.Draw(im, "RGBA")

    d.polygon([(int(W3 * 0.24), int(H3 * 0.16)), (W3 // 2, int(H3 * 0.06)), (int(W3 * 0.76), int(H3 * 0.16))], fill=(184, 182, 174), outline=(28, 34, 46), width=3)
    d.ellipse((W3 // 2 - 16, int(H3 * 0.09), W3 // 2 + 16, int(H3 * 0.15)), fill=(214, 174, 88), outline=(48, 32, 12), width=2)
    d.rectangle((int(W3 * 0.12), int(H3 * 0.20), int(W3 * 0.88), int(H3 * 0.58)), fill=(196, 194, 186), outline=(28, 34, 46), width=3)
    d.rectangle((int(W3 * 0.10), int(H3 * 0.16), int(W3 * 0.90), int(H3 * 0.21)), fill=(158, 158, 152), outline=(28, 34, 46), width=3)
    for cx_f in [0.18, 0.30, 0.42, 0.58, 0.70, 0.82]:
        cx = int(W3 * cx_f)
        d.rectangle((cx - 9, int(H3 * 0.21), cx + 9, int(H3 * 0.56)), fill=(224, 220, 210), outline=(42, 48, 60), width=2)

    d.rectangle((0, int(H3 * 0.54), W3, H3), fill=(34, 24, 20))
    gx, gy = int(W3 * 0.50), int(H3 * 0.42)
    d.ellipse((gx - 52, int(H3 * 0.51), gx + 52, int(H3 * 0.59)), fill=(142, 84, 44), outline=(24, 14, 8), width=3)
    d.line([(gx + 12, gy), (gx + 98, gy + 40)], fill=(156, 94, 48), width=14)
    d.rounded_rectangle((gx - 40, gy - 19, gx + 40, gy + 19), radius=8, fill=(132, 74, 36), outline=(24, 14, 8), width=4)
    d.rectangle((gx - 15, gy - 19, gx + 15, gy + 19), fill=(214, 174, 88), outline=(48, 32, 12), width=2)
    return im.convert("RGB").resize((w, h), Image.Resampling.LANCZOS)


def render_hormuz_gaza_full(w: int, h: int) -> Image.Image:
    S = 3
    W3, H3 = w * S, h * S
    im = draw_vertical_gradient(W3, H3, (18, 28, 54, 255), (112, 66, 60, 255))
    add_glow(im, (int(W3 * 0.36), int(H3 * 0.26), int(W3 * 0.64), int(H3 * 0.60)), (246, 98, 38, 175), radius=24)
    d = ImageDraw.Draw(im, "RGBA")

    d.polygon([(0, int(H3 * 0.46)), (int(W3 * 0.36), int(H3 * 0.38)), (int(W3 * 0.70), int(H3 * 0.42)), (W3, int(H3 * 0.39)), (W3, int(H3 * 0.50)), (0, int(H3 * 0.50))], fill=(144, 114, 84))
    d.rectangle((int(W3 * 0.14), int(H3 * 0.30), int(W3 * 0.18), int(H3 * 0.46)), fill=(38, 46, 62))
    d.ellipse((int(W3 * 0.13), int(H3 * 0.28), int(W3 * 0.19), int(H3 * 0.33)), fill=(120, 198, 244, 220))

    d.rectangle((0, int(H3 * 0.48), W3, H3), fill=(16, 36, 60))
    for wf, col in [(0.58, (12, 28, 48)), (0.72, (8, 20, 38))]:
        pts = [(x, int(H3 * wf + math.sin(x / 48.0) * 8)) for x in range(0, W3 + 20, 20)] + [(W3, H3), (0, H3)]
        d.polygon(pts, fill=col)

    tx, ty = int(W3 * 0.56), int(H3 * 0.54)
    d.polygon([(tx - 144, ty), (tx + 136, ty), (tx + 164, ty - 28), (tx - 130, ty - 28)], fill=(26, 30, 42), outline=(12, 14, 20), width=3)
    d.rectangle((tx + 64, ty - 60, tx + 112, ty - 28), fill=(214, 210, 200), outline=(20, 24, 32), width=3)
    for k, rad in enumerate([22, 32, 42, 50]):
        d.ellipse((tx - 24 - k * 26 - rad, ty - 42 - k * 20 - rad, tx - 24 - k * 26 + rad, ty - 42 - k * 20 + rad), fill=(36, 36, 44, 205 - k * 35))
    d.ellipse((tx - 56, ty - 64, tx + 14, ty - 12), fill=(238, 82, 32, 230))
    d.ellipse((tx - 36, ty - 50, tx - 2, ty - 20), fill=(255, 208, 92))
    return im.convert("RGB").resize((w, h), Image.Resampling.LANCZOS)


# ---------------------------------------------------------------------------
# Editorial World Dispatch Map (Pins 1-12 + Brief Diamonds)
# ---------------------------------------------------------------------------

def lonlat_to_xy(lon: float, lat: float, w: int, h: int) -> tuple[int, int]:
    x = int(round((lon + 180.0) / 360.0 * w))
    y = int(round((78.0 - lat) / 138.0 * h))
    return x, y


def render_world_map(w: int, h: int) -> Image.Image:
    S = 3
    W3, H3 = w * S, h * S
    im = draw_vertical_gradient(W3, H3, (20, 47, 77, 255), (14, 34, 58, 255))
    d = ImageDraw.Draw(im, "RGBA")

    grid_col = (46, 82, 120, 150)
    for lon in range(-150, 180, 30):
        gx, _ = lonlat_to_xy(lon, 0, W3, H3)
        d.line([(gx, 0), (gx, H3)], fill=grid_col, width=2)
    for lat in [-30, 0, 30, 60]:
        _, gy = lonlat_to_xy(0, lat, W3, H3)
        d.line([(0, gy), (W3, gy)], fill=(68, 110, 156, 175) if lat == 0 else grid_col, width=3 if lat == 0 else 2)

    continents = [
        [(-168, 66), (-142, 70), (-110, 72), (-82, 68), (-64, 60), (-54, 48), (-66, 44), (-76, 35), (-81, 25), (-87, 21), (-83, 10), (-78, 8), (-85, 11), (-92, 15), (-105, 20), (-112, 29), (-118, 33), (-125, 48), (-138, 59), (-160, 56)],
        [(-56, 62), (-44, 60), (-22, 70), (-20, 78), (-48, 78), (-62, 74)],
        [(-78, 9), (-68, 12), (-52, 5), (-35, -6), (-38, -15), (-44, -23), (-54, -34), (-64, -42), (-68, -54), (-74, -52), (-73, -38), (-71, -18), (-81, -5)],
        [(-9, 52), (-6, 58), (-2, 58), (1, 52), (-5, 50)],
        [(-9, 37), (-9, 43), (-2, 44), (2, 51), (8, 55), (5, 61), (16, 69), (28, 71), (36, 68), (44, 66), (48, 52), (42, 43), (29, 41), (24, 37), (18, 40), (13, 44), (8, 44), (3, 42), (-5, 36)],
        [(-17, 15), (-13, 28), (-6, 35), (10, 37), (25, 32), (33, 31), (43, 12), (51, 12), (41, -2), (40, -16), (34, -26), (20, -35), (15, -24), (12, -6), (9, 4), (2, 6), (-8, 5), (-16, 11)],
        [(44, -25), (49, -13), (50, -17), (47, -25)],
        [(28, 41), (40, 42), (48, 66), (72, 72), (105, 76), (140, 72), (175, 66), (162, 56), (142, 52), (136, 44), (129, 36), (122, 32), (114, 22), (108, 16), (104, 2), (100, 8), (97, 16), (89, 22), (80, 9), (73, 18), (68, 24), (56, 26), (50, 29), (44, 13), (35, 29), (35, 37)],
        [(131, 32), (136, 35), (141, 40), (145, 44), (140, 44), (135, 37), (130, 34)],
        [(96, 5), (105, -6), (114, -7), (107, 1)],
        [(109, 1), (117, 6), (118, -2), (111, -3)],
        [(114, -22), (130, -12), (142, -11), (153, -26), (150, -37), (138, -36), (128, -32), (115, -34)],
        [(172, -35), (178, -38), (169, -46), (166, -45)],
    ]

    land_fill = (238, 226, 198)
    land_edge = (18, 28, 44)
    for poly in continents:
        pts = [lonlat_to_xy(lon, lat, W3, H3) for lon, lat in poly]
        d.polygon(pts, fill=land_fill, outline=land_edge, width=3)

    # Equatorial Pacific El Niño band (#2)
    ex_l, ey_l = lonlat_to_xy(-165, 0, W3, H3)
    ex_r, ey_r = lonlat_to_xy(-95, 0, W3, H3)
    d.rounded_rectangle((ex_l, ey_l - 12, ex_r, ey_r + 12), radius=10, fill=(224, 72, 42, 150), outline=(255, 206, 128, 210), width=2)

    # Curved Paris-Haiti arc & brief diamond markers (Australia, Sudan, Denmark, Norway, Doha, S. Africa)
    px_p, py_p = lonlat_to_xy(3.5, 47.0, W3, H3)
    hx_h, hy_h = lonlat_to_xy(-72.3, 18.5, W3, H3)
    d.line([(px_p, py_p), ((px_p + hx_h) // 2 + 12, (py_p + hy_h) // 2 + 16), (hx_h, hy_h)], fill=(235, 194, 110, 215), width=3)
    d.ellipse((hx_h - 9, hy_h - 9, hx_h + 9, hy_h + 9), fill=(235, 194, 110), outline=(20, 24, 32), width=2)

    for b_lon, b_lat in [(10.0, 56.0), (10.0, 62.0), (25.0, 12.0), (24.0, -28.0), (138.0, -25.0), (51.5, 25.3)]:
        bx_m, by_m = lonlat_to_xy(b_lon, b_lat, W3, H3)
        d.polygon([(bx_m, by_m - 10), (bx_m + 10, by_m), (bx_m, by_m + 10), (bx_m - 10, by_m)], fill=(235, 194, 98), outline=(20, 24, 32), width=2)

    pin_font = load_font("segoeuib.ttf", 22)
    pins = [
        (1, 30.5, 50.4, (14, -4), CRIMSON),
        (2, -135.0, 0.0, (0, 0), AMBER_TAG),
        (3, 116.4, 39.9, (0, 0), CRIMSON),
        (4, -17.0, 18.1, (-8, 0), NAVY_TAG),
        (5, -66.9, 10.5, (-8, 0), TEAL_TAG),
        (6, -77.0, 38.9, (0, 0), EMERALD_TAG),
        (7, 87.5, 29.0, (12, -12), AMBER_TAG),
        (8, 47.5, 21.5, (14, 12), CRIMSON),
        (9, 75.5, 23.0, (-12, 12), AMBER_TAG),
        (10, 3.5, 47.0, (-10, -4), NAVY_TAG),
        (11, 128.5, 35.5, (14, 10), TEAL_TAG),
        (12, 35.0, 32.0, (-6, -4), CRIMSON),
    ]
    for num, lon, lat, (ox, oy), col in pins:
        px, py = lonlat_to_xy(lon, lat, W3, H3)
        px += ox
        py += oy
        r = 21
        d.ellipse((px - r - 3, py - r - 3, px + r + 3, py + r + 3), fill=(255, 255, 255))
        d.ellipse((px - r, py - r, px + r, py + r), fill=col, outline=(20, 24, 32), width=2)
        s = str(num)
        tb = d.textbbox((0, 0), s, font=pin_font)
        tw, th = tb[2] - tb[0], tb[3] - tb[1]
        d.text((px - tw // 2 - tb[0], py - th // 2 - tb[1] - 1), s, font=pin_font, fill=(255, 255, 255))

    return im.convert("RGB").resize((w, h), Image.Resampling.LANCZOS)


# ---------------------------------------------------------------------------
# Front Page Composition (V4 — Full-Bleed Painterly + High-Contrast Ticker)
# ---------------------------------------------------------------------------

def paste_full_bleed_card(
    canvas: Image.Image,
    d: ImageDraw.ImageDraw,
    x: int,
    y: int,
    cw: int,
    ch: int,
    art_img: Image.Image,
    scrim: Image.Image,
    pill_txt: str,
    pill_col: tuple[int, int, int],
    head: str,
    deck: str,
    f_pill: ImageFont.FreeTypeFont,
    f_head: ImageFont.FreeTypeFont,
    f_deck: ImageFont.FreeTypeFont,
) -> None:
    panel = art_img.convert("RGBA")
    panel.alpha_composite(scrim, (0, ch - scrim.height))
    canvas.paste(panel.convert("RGB"), (x, y))
    d.rectangle((x, y, x + cw - 1, y + ch - 1), outline=INK_DARK, width=1)
    draw_pill(d, x + 7, y + 7, pill_txt, pill_col, f_pill, pad_x=7, pad_y=2)

    tx = x + 10
    max_tw = cw - 20
    hb = d.textbbox((0, 0), head, font=f_head)
    db = d.textbbox((0, 0), deck, font=f_deck)
    if (hb[2] - hb[0]) > max_tw:
        raise ValueError(f"Card headline overflow: {head!r} ({hb[2]-hb[0]} > {max_tw})")
    if (db[2] - db[0]) > max_tw:
        raise ValueError(f"Card deck overflow: {deck!r} ({db[2]-db[0]} > {max_tw})")

    d.text((tx - hb[0], y + ch - 43 - hb[1]), head, font=f_head, fill=(255, 255, 255))
    d.text((tx - db[0], y + ch - 20 - db[1]), deck, font=f_deck, fill=(230, 224, 212))


def build() -> None:
    canvas = Image.new("RGB", (W, H), BG_IVORY)
    d = ImageDraw.Draw(canvas)

    # Fonts
    f_mast = load_font("georgiab.ttf", 42)
    f_stamp = load_font("segoeuib.ttf", 12)
    f_date = load_font("segoeuib.ttf", 22)
    f_date_sub = load_font("segoeuib.ttf", 11)

    f_pill = load_font("segoeuib.ttf", 11)
    f_hero_h = load_font("georgiab.ttf", 21)
    f_hero_s = load_font("segoeuib.ttf", 13)
    f_callout = load_font("segoeuib.ttf", 16)

    f_card_h = load_font("georgiab.ttf", 16)
    f_card_s = load_font("segoeuib.ttf", 12)

    f_tick_hdr = load_font("segoeuib.ttf", 12)
    f_tick_lead = load_font("segoeuib.ttf", 12)
    f_tick_body = load_font("segoeui.ttf", 12)

    # 1. BAND 1: MASTHEAD (y: 0..84)
    d.rectangle((0, 0, W, 54), fill=NAVY_MAST)
    d.line([(0, 3), (W, 3)], fill=GOLD_ACCENT, width=2)
    d.line([(0, 52), (W, 52)], fill=GOLD_ACCENT, width=1)

    title = "WORLD NEWS"
    tb = d.textbbox((0, 0), title, font=f_mast)
    tw, th = tb[2] - tb[0], tb[3] - tb[1]
    d.text(((W - tw) // 2 - tb[0], (54 - th) // 2 - tb[1] - 1), title, font=f_mast, fill=(255, 255, 255))

    d.text((16, 20), "6 CONTINENTS · 12 REGIONS", font=f_stamp, fill=GOLD_ACCENT)
    r_stamp = "28 SOURCED STORIES · 12 SCENES"
    rb = d.textbbox((0, 0), r_stamp, font=f_stamp)
    d.text((W - 16 - (rb[2] - rb[0]), 20), r_stamp, font=f_stamp, fill=GOLD_ACCENT)

    d.rectangle((0, 54, W, 84), fill=CRIMSON)
    date_txt = "THURSDAY, 3 DECEMBER 2026"
    db = d.textbbox((0, 0), date_txt, font=f_date)
    dw, dh = db[2] - db[0], db[3] - db[1]
    d.text(((W - dw) // 2 - db[0], 54 + (30 - dh) // 2 - db[1] - 1), date_txt, font=f_date, fill=(255, 255, 255))
    d.text((16, 63), "00:00–23:59 UTC", font=f_date_sub, fill=(255, 226, 222))
    ed_r = "WORLD EDITION"
    erb = d.textbbox((0, 0), ed_r, font=f_date_sub)
    d.text((W - 16 - (erb[2] - erb[0]), 63), ed_r, font=f_date_sub, fill=(255, 226, 222))

    # 2. BAND 2: TWIN AI HERO SCENES (y: 90..324)
    hero_specs = [
        {
            "x": 10,
            "img": WORK_PANELS / "p1_kyiv.jpg",
            "focus_y": 0.48,
            "pill": ("1 · EUROPE · WAR", CRIMSON),
            "head": "Kyiv Mall Hit in Wave of Strikes",
            "sub": "4 dead, 26 hurt at Oasis mall; 3-day toll 33+ (UN/AP)",
            "callout": None,
        },
        {
            "x": 516,
            "img": WORK_PANELS / "p2_climate.jpg",
            "focus_y": 0.46,
            "pill": ("2 · GLOBAL · CLIMATE", AMBER_TAG),
            "head": "Nov. First Month Past +2°C",
            "sub": "Prelim. Copernicus +2.05°C; WMO warns El Niño",
            "callout": "+2.05°C",
        },
    ]

    hw, hh, hy = 498, 234, 90
    hero_scrim = draw_vertical_gradient(hw, int(hh * 0.46), (10, 14, 22, 0), (10, 14, 22, 240))

    for hs in hero_specs:
        src_im = Image.open(hs["img"]).convert("RGB")
        panel = cover_crop(src_im, hw, hh, focus_y=hs["focus_y"]).convert("RGBA")
        panel.alpha_composite(hero_scrim, (0, hh - hero_scrim.height))
        canvas.paste(panel.convert("RGB"), (hs["x"], hy))
        d.rectangle((hs["x"], hy, hs["x"] + hw - 1, hy + hh - 1), outline=INK_DARK, width=2)
        draw_pill(d, hs["x"] + 10, hy + 9, hs["pill"][0], hs["pill"][1], f_pill)

        if hs["callout"]:
            cb = d.textbbox((0, 0), hs["callout"], font=f_callout)
            cw_t, ch_t = cb[2] - cb[0], cb[3] - cb[1]
            cx, cy = hs["x"] + hw - cw_t - 130, hy + 88
            d.rounded_rectangle((cx - 8, cy - 4, cx + cw_t + 9, cy + ch_t + 7), radius=4, fill=(255, 255, 255), outline=CRIMSON, width=2)
            d.line([(cx + cw_t + 9, cy + ch_t // 2 + 1), (cx + cw_t + 28, cy + ch_t // 2 + 1)], fill=(255, 255, 255), width=2)
            d.text((cx - cb[0], cy - cb[1]), hs["callout"], font=f_callout, fill=CRIMSON)

        tx = hs["x"] + 14
        hb = d.textbbox((0, 0), hs["head"], font=f_hero_h)
        sb = d.textbbox((0, 0), hs["sub"], font=f_hero_s)
        d.text((tx - hb[0], hy + hh - 54 - hb[1]), hs["head"], font=f_hero_h, fill=(255, 255, 255))
        d.text((tx - sb[0], hy + hh - 25 - sb[1]), hs["sub"], font=f_hero_s, fill=(235, 230, 220))

    # 3. BAND 3: 4 FULL-BLEED PAINTERLY SCENES (#3-#6) (y: 332..512, h=180)
    cw4 = 245
    xs4 = [10, 263, 516, 769]
    scrim_180 = draw_vertical_gradient(cw4, int(180 * 0.45), (10, 14, 22, 0), (10, 14, 22, 242))
    row3_cards = [
        (render_beijing_full, ("3 · EAST ASIA", CRIMSON), "Kim Wraps Beijing Visit", "Dec 1–3 Xi Jinping talks (AP)"),
        (render_mauritania_full, ("4 · AFRICA", NAVY_TAG), "220+ Dead Off Mauritania", "Senegal–Spain boat sinks (IOM)"),
        (render_venezuela_full, ("5 · AMERICAS", TEAL_TAG), "González Returns Home", "Exile ends in Caracas (AJ)"),
        (render_nvidia_full, ("6 · U.S. TECH", EMERALD_TAG), "Nvidia CEO Faces Senate", "China AI chips hearing (AP)"),
    ]
    for idx, (fn, (ptxt, pcol), head, deck) in enumerate(row3_cards):
        art = fn(cw4, 180)
        paste_full_bleed_card(canvas, d, xs4[idx], 332, cw4, 180, art, scrim_180, ptxt, pcol, head, deck, f_pill, f_card_h, f_card_s)

    # 4. BAND 4: WORLD DISPATCH MAP (x: 10..508) + 2 FULL-BLEED SCENES (#7-#8) (y: 520..704, h=184)
    mx, my, mw, mh = 10, 520, 498, 184
    map_img = render_world_map(mw - 2, mh - 2)
    canvas.paste(map_img, (mx + 1, my + 1))
    d.rectangle((mx, my, mx + mw - 1, my + mh - 1), outline=INK_DARK, width=1)
    draw_pill(d, mx + 8, my + 7, "WORLD DISPATCH MAP · 3 DEC 2026", NAVY_MAST, f_pill, pad_x=7, pad_y=2)
    d.rectangle((mx + 1, my + mh - 20, mx + mw - 2, my + mh - 2), fill=NAVY_MAST)
    m_foot = "PINS 1–12 LINKED TO ILLUSTRATED SCENES · ALL 6 CONTINENTS"
    mfb = d.textbbox((0, 0), m_foot, font=f_pill)
    d.text((mx + (mw - (mfb[2] - mfb[0])) // 2 - mfb[0], my + mh - 17 - mfb[1]), m_foot, font=f_pill, fill=GOLD_ACCENT)

    scrim_184 = draw_vertical_gradient(cw4, int(184 * 0.45), (10, 14, 22, 0), (10, 14, 22, 242))
    row4_cards = [
        (516, render_nepal_full, ("7 · SOUTH ASIA", AMBER_TAG), "Nepal Rules Missing Dead", "Dec 3: 3,915 declared (CNN)"),
        (769, render_riyadh_full, ("8 · MIDEAST", CRIMSON), "Houthi Strikes in Saudi", "Riyadh hit; 4 Syrian dead (Ind.)"),
    ]
    for cx, fn, (ptxt, pcol), head, deck in row4_cards:
        art = fn(cw4, 184)
        paste_full_bleed_card(canvas, d, cx, 520, cw4, 184, art, scrim_184, ptxt, pcol, head, deck, f_pill, f_card_h, f_card_s)

    # 5. BAND 5: 4 FULL-BLEED PAINTERLY SCENES (#9-#12) (y: 712..896, h=184)
    row5_cards = [
        (render_india_full, ("9 · INDIA", AMBER_TAG), "India Passes 850-Seat Bill", "+33% women's quota (Hindu)"),
        (render_france_haiti_full, ("10 · FRANCE–HAITI", NAVY_TAG), "France 134–0 Haiti Vote", "1825 debt panel (Assembly)"),
        (render_korea_full, ("11 · S. KOREA", TEAL_TAG), "Kim Keon Hee 5-Yr Term", "Supreme Court upholds (AP)"),
        (render_hormuz_gaza_full, ("12 · MIDEAST", CRIMSON), "Gaza Force & Hormuz", "500-troop plan; tanker mine hit"),
    ]
    for idx, (fn, (ptxt, pcol), head, deck) in enumerate(row5_cards):
        art = fn(cw4, 184)
        paste_full_bleed_card(canvas, d, xs4[idx], 712, cw4, 184, art, scrim_184, ptxt, pcol, head, deck, f_pill, f_card_h, f_card_s)

    # 6. BAND 6: HIGH-CONTRAST DEEP-NAVY GLOBAL DISPATCH TICKER (y: 904..1016, h=112)
    tx0, ty0, tw0, th0 = 10, 904, W - 20, 112
    d.rectangle((tx0, ty0, tx0 + tw0 - 1, ty0 + th0 - 1), fill=NAVY_MAST, outline=INK_DARK, width=1)
    d.line([(tx0, ty0 + 1), (tx0 + tw0 - 1, ty0 + 1)], fill=GOLD_ACCENT, width=2)

    hdr = "AROUND THE WORLD  ·  16 MORE VERIFIED 3 DECEMBER 2026 DISPATCHES"
    hb = d.textbbox((0, 0), hdr, font=f_tick_hdr)
    d.text((tx0 + 10 - hb[0], ty0 + 6 - hb[1]), hdr, font=f_tick_hdr, fill=GOLD_ACCENT)

    ticker_panels = [
        (
            tx0 + 6, ty0 + 25, 493, 40,
            [
                ("EUROPE:", "Denmark nuclear pact · Norway ousts Nobel chair (CNN)"),
                ("UK & EU:", "BBC Mideast review · €112B weather cost (ECB) · EU fusion"),
            ],
        ),
        (
            tx0 + 505, ty0 + 25, 493, 40,
            [
                ("AMERICAS:", "Trump signs BAAJA energy act (AP) · US–Canada trade"),
                ("ECONOMY:", "3,000+ billionaires (UBS) · IMF sees 3.1% global growth"),
            ],
        ),
        (
            tx0 + 6, ty0 + 68, 493, 40,
            [
                ("AFRICA:", "Sudan CARE Darfur drone hit · S. Africa chairs IDEA 2027"),
                ("MIDEAST:", "West Bank outposts razed; Pope Leo · Lebanon protests"),
            ],
        ),
        (
            tx0 + 505, ty0 + 68, 493, 40,
            [
                ("ASIA-PAC:", "Aus/APAC AI hub; AU$1,500 fee · China 50-nation visa-free"),
                ("GLOBAL:", "Sylhet mall fire · UN COP reset & AR7 · U-17 Brazil–Morocco"),
            ],
        ),
    ]

    for px, py, pw, ph, lines in ticker_panels:
        d.rectangle((px, py, px + pw - 1, py + ph - 1), fill=NAVY_PANEL, outline=(52, 74, 104), width=1)
        max_lw = pw - 18
        for li, (lead, body) in enumerate(lines):
            ly = py + 4 + li * 17
            lb = d.textbbox((0, 0), lead + " ", font=f_tick_lead)
            lead_w = lb[2] - lb[0]
            bb = d.textbbox((0, 0), body, font=f_tick_body)
            total_w = lead_w + (bb[2] - bb[0])
            if total_w > max_lw:
                raise ValueError(f"Ticker overflow: '{lead} {body}' ({total_w} > {max_lw})")
            d.text((px + 9, ly), lead, font=f_tick_lead, fill=GOLD_ACCENT)
            d.text((px + 9 + lead_w, ly), body, font=f_tick_body, fill=(246, 244, 238))

    final_img = add_paper_grain(canvas, seed=20261203, strength=3)

    OUT_IMG.parent.mkdir(parents=True, exist_ok=True)
    final_img.save(OUT_IMG, format="JPEG", quality=91, optimize=True, progressive=False, subsampling=0)
    size_bytes = OUT_IMG.stat().st_size
    assert size_bytes <= 1_048_576, f"Output exceeds 1 MiB: {size_bytes}"
    assert final_img.size == (1024, 1024)

    OUT_PREVIEW.parent.mkdir(parents=True, exist_ok=True)
    preview = final_img.resize((300, 300), Image.Resampling.LANCZOS)
    preview.save(OUT_PREVIEW, format="PNG")

    print(f"Saved {OUT_IMG} ({size_bytes} bytes, {final_img.size[0]}x{final_img.size[1]})")
    print(f"Saved {OUT_PREVIEW} ({OUT_PREVIEW.stat().st_size} bytes)")


if __name__ == "__main__":
    build()
