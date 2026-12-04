"""Build the V2 1024x1024 illustrated world news front page for Thursday, 3 December 2026.

Features 30 verified stories across 6 continents and 12 regions:
- 2 AI-illustrated hero scenes (Kyiv mall strike, November +2.05C climate milestone)
- 10 supersampled (3x) editorial vector scenes
- 1 editorial world dispatch map with numbered pins 1-12 linked to every illustrated scene
- 18-item verified World in Brief ledger across 3 columns
"""

import math
import random
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent
WORK_PANELS = ROOT.parent / "work" / "panels"
OUT_IMG = ROOT / "assets" / "entry.jpg"
OUT_PREVIEW = ROOT.parent / "work" / "preview_300px_v2.png"

FONTS_DIR = Path(r"C:\Windows\Fonts")

W, H = 1024, 1024

# Editorial broadsheet palette
BG_IVORY = (245, 240, 230)
CARD_CREAM = (251, 248, 241)
BRIEF_BG = (239, 232, 216)
NAVY_MAST = (14, 23, 36)
INK_DARK = (20, 25, 34)
INK_SLATE = (58, 66, 80)
GOLD_ACCENT = (207, 169, 96)
CRIMSON = (181, 31, 41)
AMBER_TAG = (196, 98, 22)
NAVY_TAG = (26, 61, 107)
TEAL_TAG = (18, 108, 108)
EMERALD_TAG = (20, 114, 72)
RULE_MUTED = (184, 173, 150)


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


def draw_pill(
    draw: ImageDraw.ImageDraw,
    x: int,
    y: int,
    text: str,
    bg: tuple[int, int, int],
    font: ImageFont.FreeTypeFont,
    pad_x: int = 7,
    pad_y: int = 3,
) -> None:
    bbox = draw.textbbox((0, 0), text, font=font)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    rw, rh = tw + pad_x * 2, th + pad_y * 2 + 2
    draw.rounded_rectangle((x, y, x + rw, y + rh), radius=3, fill=bg)
    draw.text((x + pad_x - bbox[0], y + pad_y - bbox[1]), text, font=font, fill=(255, 255, 255))


def wrap_lines(draw: ImageDraw.ImageDraw, text: str, font: ImageFont.FreeTypeFont, max_w: int) -> list[str]:
    words = text.split()
    lines: list[str] = []
    cur = ""
    for w in words:
        cand = f"{cur} {w}".strip()
        bbox = draw.textbbox((0, 0), cand, font=font)
        if bbox[2] - bbox[0] <= max_w or not cur:
            cur = cand
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


# ---------------------------------------------------------------------------
# 10 Supersampled (3x) Economist-Style Editorial Vector Scenes (#3 - #12)
# ---------------------------------------------------------------------------

def render_beijing_vector(w: int, h: int) -> Image.Image:
    S = 3
    W3, H3 = w * S, h * S
    im = draw_vertical_gradient(W3, H3, (46, 20, 28, 255), (128, 42, 34, 255))
    d = ImageDraw.Draw(im, "RGBA")
    d.ellipse((W3 * 0.2, H3 * 0.1, W3 * 0.8, H3 * 0.9), fill=(214, 128, 52, 70))
    d.polygon([(0, 0), (W3, 0), (W3, int(H3 * 0.20)), (0, int(H3 * 0.20))], fill=(92, 18, 22))
    d.rectangle((0, int(H3 * 0.19), W3, int(H3 * 0.24)), fill=(208, 162, 76))
    d.rectangle((0, int(H3 * 0.24), W3, int(H3 * 0.27)), fill=(32, 16, 20))
    for px_f in [0.06, 0.20, 0.75, 0.89]:
        px, pw = int(W3 * px_f), int(W3 * 0.055)
        d.rectangle((px, int(H3 * 0.27), px + pw, H3), fill=(140, 26, 30), outline=(40, 12, 14), width=3)
        d.rectangle((px + 4, int(H3 * 0.27), px + int(pw * 0.35), H3), fill=(176, 44, 42, 130))
    d.rectangle((int(W3 * 0.28), int(H3 * 0.27), int(W3 * 0.72), H3), fill=(116, 18, 24))
    cx, cy = W3 // 2, int(H3 * 0.48)
    d.ellipse((cx - 48, cy - 48, cx + 48, cy + 48), fill=(216, 170, 74), outline=(54, 18, 16), width=4)
    d.ellipse((cx - 34, cy - 34, cx + 34, cy + 34), fill=(150, 24, 28), outline=(235, 198, 108), width=3)
    for fx in [int(W3 * 0.34), int(W3 * 0.66)]:
        d.line([(fx, int(H3 * 0.30)), (fx, H3)], fill=(218, 178, 86), width=5)
        d.polygon([(fx, int(H3 * 0.31)), (fx - 10, int(H3 * 0.34)), (fx + 10, int(H3 * 0.34))], fill=(235, 198, 96))
        side = -1 if fx < cx else 1
        d.polygon(
            [(fx, int(H3 * 0.36)), (fx + side * 56, int(H3 * 0.42)), (fx + side * 38, int(H3 * 0.78)), (fx, int(H3 * 0.76))],
            fill=(186, 26, 32), outline=(46, 12, 14), width=3,
        )
    for lx in [int(W3 * 0.16), int(W3 * 0.84)]:
        d.line([(lx, int(H3 * 0.24)), (lx, int(H3 * 0.36))], fill=(224, 186, 98), width=4)
        d.ellipse((lx - 22, int(H3 * 0.36), lx + 22, int(H3 * 0.54)), fill=(232, 72, 42), outline=(44, 12, 12), width=3)
        d.ellipse((lx - 12, int(H3 * 0.40), lx + 12, int(H3 * 0.50)), fill=(255, 208, 104, 180))
    d.rectangle((int(W3 * 0.35), int(H3 * 0.78), int(W3 * 0.65), H3), fill=(26, 20, 24))
    for sx, dir_s in [(int(W3 * 0.43), 1), (int(W3 * 0.57), -1)]:
        d.ellipse((sx - 20, int(H3 * 0.52), sx + 20, int(H3 * 0.66)), fill=(24, 24, 30))
        d.polygon([(sx - 36, int(H3 * 0.90)), (sx - 26, int(H3 * 0.66)), (sx + 26, int(H3 * 0.66)), (sx + 36, int(H3 * 0.90))], fill=(24, 24, 30))
        d.line([(sx + dir_s * 10, int(H3 * 0.71)), (cx, int(H3 * 0.74))], fill=(24, 24, 30), width=12)
    d.rectangle((0, int(H3 * 0.88), W3, H3), fill=(22, 16, 20, 230))
    return im.convert("RGB").resize((w, h), Image.Resampling.LANCZOS)


def render_mauritania_vector(w: int, h: int) -> Image.Image:
    S = 3
    W3, H3 = w * S, h * S
    im = draw_vertical_gradient(W3, H3, (22, 34, 58, 255), (56, 76, 102, 255))
    d = ImageDraw.Draw(im, "RGBA")
    d.polygon([(0, 0), (W3, 0), (W3, int(H3 * 0.36)), (int(W3 * 0.55), int(H3 * 0.42)), (0, int(H3 * 0.30))], fill=(18, 26, 44, 190))
    d.polygon(
        [(int(W3 * 0.52), int(H3 * 0.54)), (int(W3 * 0.74), int(H3 * 0.47)), (W3, int(H3 * 0.50)), (W3, int(H3 * 0.58)), (int(W3 * 0.50), int(H3 * 0.58))],
        fill=(188, 160, 118),
    )
    bx, by = int(W3 * 0.16), int(H3 * 0.52)
    d.polygon([(bx - 36, by + 10), (bx + 36, by + 10), (bx + 46, by - 4), (bx - 26, by - 4)], fill=(20, 28, 40))
    d.rectangle((bx - 14, by - 20, bx + 16, by - 4), fill=(26, 36, 52))
    d.polygon([(bx + 16, by - 14), (int(W3 * 0.72), int(H3 * 0.68)), (int(W3 * 0.54), int(H3 * 0.86))], fill=(248, 206, 110, 75))
    d.ellipse((bx + 8, by - 20, bx + 24, by - 6), fill=(255, 232, 160))
    wave_layers = [(0.54, (24, 48, 78), 12, 0.0), (0.64, (19, 39, 66), 16, 1.3), (0.75, (14, 30, 52), 18, 2.5), (0.86, (10, 22, 40), 14, 3.6)]
    for idx, (yf, col, amp, phase) in enumerate(wave_layers):
        pts = [(x, int(H3 * yf + math.sin(x / 60.0 + phase) * amp)) for x in range(0, W3 + 20, 20)]
        pts.extend([(W3, H3), (0, H3)])
        d.polygon(pts, fill=col)
        if idx == 1:
            hx, hy = int(W3 * 0.56), int(H3 * 0.67)
            d.polygon(
                [(hx - 105, hy + 18), (hx - 66, hy - 28), (hx + 20, hy - 36), (hx + 96, hy - 8), (hx + 104, hy + 20)],
                fill=(42, 30, 24), outline=(16, 14, 18), width=4,
            )
            d.line([(hx - 60, hy - 23), (hx + 20, hy - 32), (hx + 88, hy - 8)], fill=(224, 184, 118, 210), width=4)
            # Crisp pale sea-foam wave crest highlights for 300px clarity
            d.arc((hx - 130, hy + 8, hx - 30, hy + 46), 190, 340, fill=(140, 178, 214, 180), width=4)
            d.arc((hx + 20, hy + 10, hx + 135, hy + 48), 195, 345, fill=(140, 178, 214, 180), width=4)
    return im.convert("RGB").resize((w, h), Image.Resampling.LANCZOS)


def render_venezuela_vector(w: int, h: int) -> Image.Image:
    S = 3
    W3, H3 = w * S, h * S
    im = draw_vertical_gradient(W3, H3, (74, 142, 192, 255), (218, 228, 226, 255))
    d = ImageDraw.Draw(im, "RGBA")
    d.ellipse((int(W3 * 0.72), int(H3 * 0.08), int(W3 * 0.88), int(H3 * 0.34)), fill=(255, 242, 190, 130))
    d.polygon(
        [(0, int(H3 * 0.64)), (int(W3 * 0.20), int(H3 * 0.38)), (int(W3 * 0.40), int(H3 * 0.48)), (int(W3 * 0.62), int(H3 * 0.26)), (int(W3 * 0.84), int(H3 * 0.38)), (W3, int(H3 * 0.32)), (W3, int(H3 * 0.74)), (0, int(H3 * 0.74))],
        fill=(42, 84, 66), outline=(24, 48, 40), width=3,
    )
    d.polygon(
        [(0, int(H3 * 0.68)), (int(W3 * 0.30), int(H3 * 0.50)), (int(W3 * 0.56), int(H3 * 0.55)), (int(W3 * 0.88), int(H3 * 0.44)), (W3, int(H3 * 0.50)), (W3, int(H3 * 0.75)), (0, int(H3 * 0.75))],
        fill=(58, 108, 78),
    )
    d.polygon([(0, int(H3 * 0.29)), (int(W3 * 0.28), int(H3 * 0.32)), (int(W3 * 0.34), int(H3 * 0.40)), (int(W3 * 0.30), int(H3 * 0.48)), (0, int(H3 * 0.48))], fill=(242, 238, 228), outline=(34, 44, 58), width=4)
    d.rectangle((0, int(H3 * 0.37), int(W3 * 0.31), int(H3 * 0.40)), fill=(26, 72, 136))
    for s in range(6):
        sx, sy = int(W3 * 0.26) + s * 18, int(H3 * 0.46) + s * 16
        d.rectangle((sx, sy, sx + 30, sy + 12), fill=(198, 196, 188), outline=(34, 40, 48), width=2)
    d.line([(int(W3 * 0.27), int(H3 * 0.39)), (int(W3 * 0.44), int(H3 * 0.66))], fill=(48, 56, 68), width=4)
    px, py = int(W3 * 0.30), int(H3 * 0.38)
    d.ellipse((px - 11, py - 20, px + 11, py + 2), fill=(214, 174, 146), outline=(24, 24, 30), width=3)
    d.arc((px - 11, py - 22, px + 11, py - 4), 180, 360, fill=(232, 232, 236), width=6)
    d.polygon([(px - 17, py + 48), (px - 13, py + 4), (px + 13, py + 4), (px + 17, py + 48)], fill=(22, 32, 48))
    d.line([(px + 11, py + 10), (px + 28, py - 12)], fill=(22, 32, 48), width=8)
    d.rectangle((0, int(H3 * 0.72), W3, H3), fill=(48, 52, 60))
    for fx_f, fy_f, fw_f in [(0.52, 0.44, 0.14), (0.68, 0.36, 0.16), (0.83, 0.42, 0.14)]:
        fx, fy, fw, fh = int(W3 * fx_f), int(H3 * fy_f), int(W3 * fw_f), int(H3 * 0.22)
        d.line([(fx, fy), (fx, int(H3 * 0.85))], fill=(30, 30, 36), width=4)
        d.rectangle((fx, fy, fx + fw, fy + fh // 3), fill=(238, 196, 38))
        d.rectangle((fx, fy + fh // 3, fx + fw, fy + 2 * fh // 3), fill=(24, 62, 152))
        d.rectangle((fx, fy + 2 * fh // 3, fx + fw, fy + fh), fill=(198, 34, 42))
        d.rectangle((fx, fy, fx + fw, fy + fh), outline=(28, 28, 34), width=2)
    for cx_i in range(int(W3 * 0.40), W3, 36):
        ch = 64 + ((cx_i * 17) % 28)
        d.ellipse((cx_i - 12, H3 - ch - 22, cx_i + 12, H3 - ch + 2), fill=(24, 28, 36))
        d.polygon([(cx_i - 20, H3), (cx_i - 14, H3 - ch), (cx_i + 14, H3 - ch), (cx_i + 20, H3)], fill=(24, 28, 36))
    return im.convert("RGB").resize((w, h), Image.Resampling.LANCZOS)


def render_nvidia_vector(w: int, h: int) -> Image.Image:
    S = 3
    W3, H3 = w * S, h * S
    im = draw_vertical_gradient(W3, H3, (16, 26, 36, 255), (34, 52, 58, 255))
    d = ImageDraw.Draw(im, "RGBA")
    trace_col = (52, 196, 120, 110)
    for ty in [0.18, 0.34, 0.50, 0.66]:
        y = int(H3 * ty)
        d.line([(0, y), (int(W3 * 0.32), y), (int(W3 * 0.38), y - 20)], fill=trace_col, width=4)
        d.line([(W3, y), (int(W3 * 0.68), y), (int(W3 * 0.62), y - 20)], fill=trace_col, width=4)
    for cx_f in [0.10, 0.24, 0.76, 0.90]:
        cx = int(W3 * cx_f)
        d.rectangle((cx - 22, 0, cx + 22, int(H3 * 0.72)), fill=(208, 198, 178, 55), outline=(228, 218, 196, 90), width=2)
    dx, dy, ds = int(W3 * 0.50), int(H3 * 0.40), int(H3 * 0.25)
    d.rounded_rectangle((dx - ds, dy - ds, dx + ds, dy + ds), radius=14, fill=(14, 58, 42, 220), outline=(88, 224, 146), width=4)
    d.rounded_rectangle((dx - ds + 22, dy - ds + 22, dx + ds - 22, dy + ds - 22), radius=8, fill=(24, 96, 66), outline=(146, 244, 184), width=3)
    for off in range(-ds + 24, ds - 16, 24):
        d.line([(dx + off, dy - ds - 14), (dx + off, dy - ds)], fill=(214, 180, 96), width=4)
        d.line([(dx - ds - 14, dy + off), (dx - ds, dy + off)], fill=(214, 180, 96), width=4)
        d.line([(dx + ds, dy + off), (dx + ds + 14, dy + off)], fill=(214, 180, 96), width=4)
    wx, wy = W3 // 2, int(H3 * 0.54)
    d.ellipse((wx - 28, wy - 62, wx + 28, wy - 4), fill=(22, 24, 30), outline=(228, 220, 200, 140), width=3)
    d.polygon([(wx - 76, int(H3 * 0.84)), (wx - 48, wy), (wx + 48, wy), (wx + 76, int(H3 * 0.84))], fill=(18, 20, 26), outline=(72, 78, 90), width=3)
    d.polygon([(wx - 14, wy), (wx, wy + 44), (wx + 14, wy)], fill=(48, 52, 62))
    d.rectangle((0, int(H3 * 0.78), W3, H3), fill=(76, 36, 22), outline=(26, 12, 8), width=4)
    d.rectangle((0, int(H3 * 0.78), W3, int(H3 * 0.81)), fill=(122, 66, 38))
    for mx, lean in [(wx - 56, 22), (wx + 56, -22)]:
        d.rectangle((mx - 12, int(H3 * 0.76), mx + 12, int(H3 * 0.82)), fill=(28, 30, 36))
        d.line([(mx, int(H3 * 0.76)), (mx + lean, int(H3 * 0.62))], fill=(198, 182, 134), width=5)
        d.ellipse((mx + lean - 8, int(H3 * 0.60), mx + lean + 8, int(H3 * 0.64)), fill=(30, 32, 38), outline=(218, 198, 140), width=2)
    return im.convert("RGB").resize((w, h), Image.Resampling.LANCZOS)


def render_nepal_vector(w: int, h: int) -> Image.Image:
    S = 3
    W3, H3 = w * S, h * S
    im = draw_vertical_gradient(W3, H3, (22, 34, 68, 255), (98, 118, 156, 255))
    d = ImageDraw.Draw(im, "RGBA")
    ridges = [
        [(0, int(H3 * 0.64)), (int(W3 * 0.14), int(H3 * 0.24)), (int(W3 * 0.22), int(H3 * 0.34)), (int(W3 * 0.34), int(H3 * 0.16)), (int(W3 * 0.48), int(H3 * 0.56))],
        [(int(W3 * 0.30), int(H3 * 0.60)), (int(W3 * 0.52), int(H3 * 0.10)), (int(W3 * 0.66), int(H3 * 0.34)), (int(W3 * 0.78), int(H3 * 0.58))],
        [(int(W3 * 0.60), int(H3 * 0.60)), (int(W3 * 0.82), int(H3 * 0.18)), (int(W3 * 0.91), int(H3 * 0.28)), (W3, int(H3 * 0.22)), (W3, int(H3 * 0.64))],
    ]
    for r in ridges:
        d.polygon(r, fill=(72, 92, 126), outline=(22, 28, 46), width=3)
    snow_polys = [
        [(int(W3 * 0.14), int(H3 * 0.24)), (int(W3 * 0.08), int(H3 * 0.39)), (int(W3 * 0.16), int(H3 * 0.36)), (int(W3 * 0.22), int(H3 * 0.34))],
        [(int(W3 * 0.34), int(H3 * 0.16)), (int(W3 * 0.27), int(H3 * 0.34)), (int(W3 * 0.35), int(H3 * 0.30)), (int(W3 * 0.40), int(H3 * 0.34))],
        [(int(W3 * 0.52), int(H3 * 0.10)), (int(W3 * 0.42), int(H3 * 0.33)), (int(W3 * 0.53), int(H3 * 0.28)), (int(W3 * 0.60), int(H3 * 0.32))],
        [(int(W3 * 0.82), int(H3 * 0.18)), (int(W3 * 0.73), int(H3 * 0.36)), (int(W3 * 0.83), int(H3 * 0.31)), (int(W3 * 0.90), int(H3 * 0.35))],
    ]
    for sp in snow_polys:
        d.polygon(sp, fill=(238, 242, 248))
    d.polygon([(0, int(H3 * 0.48)), (int(W3 * 0.38), int(H3 * 0.64)), (0, int(H3 * 0.84))], fill=(42, 54, 50))
    d.polygon([(W3, int(H3 * 0.46)), (int(W3 * 0.62), int(H3 * 0.64)), (W3, int(H3 * 0.84))], fill=(34, 46, 44))
    d.polygon([(int(W3 * 0.36), int(H3 * 0.60)), (int(W3 * 0.64), int(H3 * 0.60)), (int(W3 * 0.82), H3), (int(W3 * 0.18), H3)], fill=(122, 96, 76))
    flag_cols = [(36, 98, 186), (242, 240, 232), (204, 46, 46), (38, 138, 76), (238, 186, 46)]
    rope_pts = [(int(W3 * (0.06 + (i / 12.0) * 0.88)), int(H3 * (0.36 + math.sin((i / 12.0) * math.pi) * 0.10))) for i in range(13)]
    d.line(rope_pts, fill=(26, 26, 32), width=3)
    for i in range(10):
        t = (i + 0.5) / 10.5
        fx, fy = int(W3 * (0.10 + t * 0.80)), int(H3 * (0.36 + math.sin(t * math.pi) * 0.10))
        d.polygon([(fx, fy), (fx + 32, fy + 2), (fx + 28, fy + 30), (fx - 3, fy + 28)], fill=flag_cols[i % 5], outline=(28, 28, 34), width=2)
    d.polygon([(0, int(H3 * 0.78)), (W3, int(H3 * 0.78)), (W3, H3), (0, H3)], fill=(20, 22, 28))
    for cx_f in [0.16, 0.27, 0.38, 0.50, 0.62, 0.73, 0.84]:
        cx, cy = int(W3 * cx_f), int(H3 * 0.86) + ((int(W3 * cx_f) * 7) % 12)
        d.ellipse((cx - 24, cy - 28, cx + 24, cy + 14), fill=(255, 188, 70, 80))
        d.polygon([(cx - 11, cy + 2), (cx + 11, cy + 2), (cx + 7, cy + 14), (cx - 7, cy + 14)], fill=(198, 152, 68), outline=(40, 26, 12), width=2)
        d.polygon([(cx, cy - 18), (cx + 6, cy - 3), (cx, cy + 2), (cx - 6, cy - 3)], fill=(255, 228, 124))
    return im.convert("RGB").resize((w, h), Image.Resampling.LANCZOS)


def render_riyadh_vector(w: int, h: int) -> Image.Image:
    S = 3
    W3, H3 = w * S, h * S
    im = draw_vertical_gradient(W3, H3, (14, 22, 46, 255), (68, 54, 86, 255))
    d = ImageDraw.Draw(im, "RGBA")
    d.rectangle((0, int(H3 * 0.60), W3, H3), fill=(52, 40, 64))
    for tx_f, ty_f, tw_f in [(0.08, 0.52, 0.09), (0.21, 0.42, 0.10), (0.64, 0.36, 0.11), (0.78, 0.46, 0.10), (0.89, 0.54, 0.08)]:
        tx, ty, tw = int(W3 * tx_f), int(H3 * ty_f), int(W3 * tw_f)
        d.rectangle((tx, ty, tx + tw, H3), fill=(24, 28, 46), outline=(14, 16, 28), width=3)
        for wy in range(ty + 16, int(H3 * 0.88), 22):
            d.line([(tx + 8, wy), (tx + tw - 8, wy)], fill=(120, 144, 188, 75), width=3)
    sx, sy = int(W3 * 0.69), int(H3 * 0.42)
    for k, rad in enumerate([16, 22, 28, 34]):
        d.ellipse((sx + k * 20 - rad, sy - k * 14 - rad, sx + k * 20 + rad, sy - k * 14 + rad), fill=(116, 118, 132, 155 - k * 25))
    d.ellipse((sx - 10, sy - 8, sx + 10, sy + 12), fill=(242, 128, 48, 220))
    kx, kw, ky = int(W3 * 0.44), int(W3 * 0.16), int(H3 * 0.15)
    d.polygon([(kx - kw // 2, H3), (kx - int(kw * 0.36), ky), (kx + int(kw * 0.36), ky), (kx + kw // 2, H3)], fill=(42, 54, 82), outline=(16, 20, 34), width=3)
    cut_pts = [(int(kx + (-1.0 + 2.0 * (i / 20.0)) * (kw * 0.25)), int(ky + 92 - (1.0 - (-1.0 + 2.0 * (i / 20.0)) ** 2) * 80)) for i in range(21)]
    cut_pts.extend([(int(kx + kw * 0.25), ky + 14), (int(kx - kw * 0.25), ky + 14)])
    d.polygon(cut_pts, fill=(24, 28, 56))
    d.rectangle((int(kx - kw * 0.34), ky + 7, int(kx + kw * 0.34), ky + 17), fill=(198, 214, 240), outline=(22, 26, 44), width=2)
    pts = [(int(W3 * (0.14 + (i / 24.0) * 0.56)), int(H3 * (0.82 - math.sin((i / 24.0) * math.pi * 0.78) * 0.64))) for i in range(25)]
    d.line(pts, fill=(255, 222, 130, 230), width=6)
    d.line(pts, fill=(255, 255, 240), width=2)
    ix, iy = pts[-1]
    d.ellipse((ix - 30, iy - 30, ix + 30, iy + 30), fill=(242, 88, 46, 125))
    d.ellipse((ix - 14, iy - 14, ix + 14, iy + 14), fill=(255, 232, 148))
    d.rectangle((0, int(H3 * 0.88), W3, H3), fill=(18, 18, 28, 235))
    return im.convert("RGB").resize((w, h), Image.Resampling.LANCZOS)


def render_india_vector(w: int, h: int) -> Image.Image:
    S = 3
    W3, H3 = w * S, h * S
    im = draw_vertical_gradient(W3, H3, (46, 68, 108, 255), (222, 166, 98, 255))
    d = ImageDraw.Draw(im, "RGBA")
    # Warm saffron-white-green horizon band behind Sansad Bhavan colonnade
    d.rectangle((0, int(H3 * 0.62), W3, int(H3 * 0.70)), fill=(238, 138, 56, 120))
    d.rectangle((0, int(H3 * 0.70), W3, int(H3 * 0.78)), fill=(244, 240, 230, 120))
    d.rectangle((0, int(H3 * 0.78), W3, H3), fill=(32, 122, 68, 150))

    # Classical New Delhi circular sandstone Parliament colonnade & dome
    cx, base_y = W3 // 2, int(H3 * 0.86)
    d.ellipse((cx - int(W3 * 0.24), int(H3 * 0.24), cx + int(W3 * 0.24), int(H3 * 0.56)), fill=(168, 118, 86), outline=(48, 28, 18), width=3)
    d.rectangle((int(W3 * 0.14), int(H3 * 0.40), int(W3 * 0.86), base_y), fill=(214, 174, 134), outline=(48, 28, 18), width=3)
    d.rectangle((int(W3 * 0.12), int(H3 * 0.36), int(W3 * 0.88), int(H3 * 0.42)), fill=(184, 124, 88), outline=(48, 28, 18), width=3)
    # Colonnade pillars
    for i in range(9):
        px = int(W3 * (0.18 + i * 0.08))
        d.rectangle((px - 8, int(H3 * 0.43), px + 8, base_y - 8), fill=(236, 210, 178), outline=(58, 34, 22), width=2)
    # Hemispherical seating arcs (850-seat expansion motif) in warm gold overlay
    for r_f, col in [(0.16, (255, 220, 130, 220)), (0.12, (255, 198, 92, 220)), (0.08, (181, 31, 41, 220))]:
        rr = int(W3 * r_f)
        d.arc((cx - rr, base_y - rr, cx + rr, base_y + rr), 185, 355, fill=col, width=7)
    d.rectangle((0, base_y, W3, H3), fill=(36, 26, 22))
    return im.convert("RGB").resize((w, h), Image.Resampling.LANCZOS)


def render_france_haiti_vector(w: int, h: int) -> Image.Image:
    S = 3
    W3, H3 = w * S, h * S
    im = draw_vertical_gradient(W3, H3, (28, 42, 74, 255), (144, 118, 114, 255))
    d = ImageDraw.Draw(im, "RGBA")
    # Palais Bourbon classical pediment on left
    d.polygon([(int(W3 * 0.06), int(H3 * 0.38)), (int(W3 * 0.28), int(H3 * 0.22)), (int(W3 * 0.50), int(H3 * 0.38))], fill=(216, 206, 188), outline=(34, 38, 48), width=3)
    d.rectangle((int(W3 * 0.08), int(H3 * 0.38), int(W3 * 0.48), int(H3 * 0.80)), fill=(198, 188, 170), outline=(34, 38, 48), width=3)
    for cx_f in [0.13, 0.21, 0.29, 0.37, 0.44]:
        cx = int(W3 * cx_f)
        d.rectangle((cx - 8, int(H3 * 0.40), cx + 8, int(H3 * 0.78)), fill=(234, 226, 210), outline=(42, 46, 56), width=2)
    # Atlantic water & Haiti palm horizon on right
    d.rectangle((0, int(H3 * 0.76), W3, H3), fill=(24, 48, 82))
    # Gilded scales of justice / parchment scroll bridge on right
    sx, sy = int(W3 * 0.74), int(H3 * 0.44)
    d.line([(sx, int(H3 * 0.24)), (sx, int(H3 * 0.76))], fill=(224, 186, 98), width=6)
    d.line([(sx - 76, int(H3 * 0.34)), (sx + 76, int(H3 * 0.34))], fill=(224, 186, 98), width=5)
    for pan_x in [sx - 70, sx + 70]:
        d.line([(pan_x, int(H3 * 0.34)), (pan_x - 24, int(H3 * 0.56))], fill=(224, 186, 98), width=3)
        d.line([(pan_x, int(H3 * 0.34)), (pan_x + 24, int(H3 * 0.56))], fill=(224, 186, 98), width=3)
        d.pieslice((pan_x - 28, int(H3 * 0.52), pan_x + 28, int(H3 * 0.64)), 0, 180, fill=(216, 174, 80), outline=(48, 32, 16), width=2)
    # Rolled 1825 parchment ribbon
    d.rounded_rectangle((int(W3 * 0.54), int(H3 * 0.68), int(W3 * 0.92), int(H3 * 0.84)), radius=8, fill=(238, 224, 190), outline=(68, 44, 24), width=3)
    d.ellipse((int(W3 * 0.88), int(H3 * 0.68), int(W3 * 0.94), int(H3 * 0.84)), fill=(214, 192, 148), outline=(68, 44, 24), width=3)
    return im.convert("RGB").resize((w, h), Image.Resampling.LANCZOS)


def render_korea_vector(w: int, h: int) -> Image.Image:
    S = 3
    W3, H3 = w * S, h * S
    im = draw_vertical_gradient(W3, H3, (20, 38, 64, 255), (84, 108, 138, 255))
    d = ImageDraw.Draw(im, "RGBA")
    # Supreme Court classical pediment & stone facade
    d.polygon([(int(W3 * 0.24), int(H3 * 0.22)), (W3 // 2, int(H3 * 0.08)), (int(W3 * 0.76), int(H3 * 0.22))], fill=(180, 178, 170), outline=(28, 34, 46), width=3)
    d.ellipse((W3 // 2 - 18, int(H3 * 0.13), W3 // 2 + 18, int(H3 * 0.20)), fill=(214, 174, 88), outline=(48, 32, 12), width=2)
    d.rectangle((int(W3 * 0.12), int(H3 * 0.26), int(W3 * 0.88), int(H3 * 0.82)), fill=(196, 194, 186), outline=(28, 34, 46), width=3)
    d.rectangle((int(W3 * 0.10), int(H3 * 0.22), int(W3 * 0.90), int(H3 * 0.28)), fill=(158, 158, 152), outline=(28, 34, 46), width=3)
    for cx_f in [0.18, 0.30, 0.42, 0.58, 0.70, 0.82]:
        cx = int(W3 * cx_f)
        d.rectangle((cx - 10, int(H3 * 0.28), cx + 10, int(H3 * 0.80)), fill=(224, 220, 210), outline=(42, 48, 60), width=2)
    # Prominent wooden judicial gavel & sound block in foreground
    d.rectangle((0, int(H3 * 0.76), W3, H3), fill=(36, 26, 22))
    gx, gy = int(W3 * 0.50), int(H3 * 0.62)
    d.ellipse((gx - 58, int(H3 * 0.74), gx + 58, int(H3 * 0.86)), fill=(142, 84, 44), outline=(24, 14, 8), width=3)
    d.line([(gx + 12, gy), (gx + 108, gy + 56)], fill=(156, 94, 48), width=16)
    d.rounded_rectangle((gx - 46, gy - 26, gx + 46, gy + 26), radius=8, fill=(132, 74, 36), outline=(24, 14, 8), width=4)
    d.rectangle((gx - 18, gy - 26, gx + 18, gy + 26), fill=(214, 174, 88), outline=(48, 32, 12), width=2)
    return im.convert("RGB").resize((w, h), Image.Resampling.LANCZOS)


def render_hormuz_gaza_vector(w: int, h: int) -> Image.Image:
    S = 3
    W3, H3 = w * S, h * S
    im = draw_vertical_gradient(W3, H3, (18, 28, 52, 255), (108, 66, 62, 255))
    d = ImageDraw.Draw(im, "RGBA")
    # Coastal dunes horizon + distant coastal patrol watchtower & beacon on left
    d.polygon([(0, int(H3 * 0.54)), (int(W3 * 0.36), int(H3 * 0.44)), (int(W3 * 0.70), int(H3 * 0.50)), (W3, int(H3 * 0.46)), (W3, int(H3 * 0.62)), (0, int(H3 * 0.62))], fill=(144, 114, 84))
    d.rectangle((int(W3 * 0.14), int(H3 * 0.36), int(W3 * 0.18), int(H3 * 0.56)), fill=(38, 46, 62))
    d.ellipse((int(W3 * 0.13), int(H3 * 0.33), int(W3 * 0.19), int(H3 * 0.39)), fill=(120, 198, 244, 210))
    # Dark strait waters
    d.rectangle((0, int(H3 * 0.60), W3, H3), fill=(16, 36, 60))
    for wf, col in [(0.72, (12, 28, 48)), (0.84, (8, 20, 38))]:
        pts = [(x, int(H3 * wf + math.sin(x / 48.0) * 8)) for x in range(0, W3 + 20, 20)] + [(W3, H3), (0, H3)]
        d.polygon(pts, fill=col)
    # Stricken oil tanker silhouette emitting crimson fire & billowing dark smoke
    tx, ty = int(W3 * 0.56), int(H3 * 0.68)
    d.polygon([(tx - 150, ty), (tx + 140, ty), (tx + 170, ty - 34), (tx - 135, ty - 34)], fill=(26, 30, 42), outline=(12, 14, 20), width=3)
    d.rectangle((tx + 68, ty - 74, tx + 118, ty - 34), fill=(214, 210, 200), outline=(20, 24, 32), width=3)
    for k, rad in enumerate([24, 34, 44, 54]):
        d.ellipse((tx - 24 - k * 28 - rad, ty - 54 - k * 24 - rad, tx - 24 - k * 28 + rad, ty - 54 - k * 24 + rad), fill=(36, 36, 44, 200 - k * 35))
    d.ellipse((tx - 58, ty - 76, tx + 16, ty - 14), fill=(234, 78, 32, 220))
    d.ellipse((tx - 38, ty - 60, tx - 2, ty - 24), fill=(255, 204, 88))
    return im.convert("RGB").resize((w, h), Image.Resampling.LANCZOS)


# ---------------------------------------------------------------------------
# Editorial World Map (Band 4 Left) with 12 Numbered Pins
# ---------------------------------------------------------------------------

def lonlat_to_xy(lon: float, lat: float, w: int, h: int) -> tuple[int, int]:
    x = int(round((lon + 180.0) / 360.0 * w))
    # Equirectangular cropped from -60S to +78N for balanced landmass framing
    y = int(round((78.0 - lat) / 138.0 * h))
    return x, y


def render_world_map(w: int, h: int) -> Image.Image:
    S = 3
    W3, H3 = w * S, h * S
    im = draw_vertical_gradient(W3, H3, (22, 46, 74, 255), (16, 35, 58, 255))
    d = ImageDraw.Draw(im, "RGBA")

    # 30-degree latitude/longitude graticule
    grid_col = (44, 78, 114, 150)
    for lon in range(-150, 180, 30):
        gx, _ = lonlat_to_xy(lon, 0, W3, H3)
        d.line([(gx, 0), (gx, H3)], fill=grid_col, width=2)
    for lat in [-30, 0, 30, 60]:
        _, gy = lonlat_to_xy(0, lat, W3, H3)
        d.line([(0, gy), (W3, gy)], fill=(64, 104, 146, 170) if lat == 0 else grid_col, width=3 if lat == 0 else 2)

    # Stylized accurate continent polygons (lon, lat)
    continents = [
        # North & Central America
        [(-168, 66), (-142, 70), (-110, 72), (-82, 68), (-64, 60), (-54, 48), (-66, 44), (-76, 35), (-81, 25), (-87, 21), (-83, 10), (-78, 8), (-85, 11), (-92, 15), (-105, 20), (-112, 29), (-118, 33), (-125, 48), (-138, 59), (-160, 56)],
        # Greenland
        [(-56, 62), (-44, 60), (-22, 70), (-20, 78), (-48, 78), (-62, 74)],
        # South America
        [(-78, 9), (-68, 12), (-52, 5), (-35, -6), (-38, -15), (-44, -23), (-54, -34), (-64, -42), (-68, -54), (-74, -52), (-73, -38), (-71, -18), (-81, -5)],
        # UK & Ireland
        [(-9, 52), (-6, 58), (-2, 58), (1, 52), (-5, 50)],
        # Continental Europe + Scandinavia
        [(-9, 37), (-9, 43), (-2, 44), (2, 51), (8, 55), (5, 61), (16, 69), (28, 71), (36, 68), (44, 66), (48, 52), (42, 43), (29, 41), (24, 37), (18, 40), (13, 44), (8, 44), (3, 42), (-5, 36)],
        # Africa
        [(-17, 15), (-13, 28), (-6, 35), (10, 37), (25, 32), (33, 31), (43, 12), (51, 12), (41, -2), (40, -16), (34, -26), (20, -35), (15, -24), (12, -6), (9, 4), (2, 6), (-8, 5), (-16, 11)],
        # Madagascar
        [(44, -25), (49, -13), (50, -17), (47, -25)],
        # Eurasia / Arabia / India / SE Asia / China / Siberia
        [(28, 41), (40, 42), (48, 66), (72, 72), (105, 76), (140, 72), (175, 66), (162, 56), (142, 52), (136, 44), (129, 36), (122, 32), (114, 22), (108, 16), (104, 2), (100, 8), (97, 16), (89, 22), (80, 9), (73, 18), (68, 24), (56, 26), (50, 29), (44, 13), (35, 29), (35, 37)],
        # Japan
        [(131, 32), (136, 35), (141, 40), (145, 44), (140, 44), (135, 37), (130, 34)],
        # Maritime SE Asia (Sumatra / Borneo / Java)
        [(96, 5), (105, -6), (114, -7), (107, 1)],
        [(109, 1), (117, 6), (118, -2), (111, -3)],
        # Australia
        [(114, -22), (130, -12), (142, -11), (153, -26), (150, -37), (138, -36), (128, -32), (115, -34)],
        # New Zealand
        [(172, -35), (178, -38), (169, -46), (166, -45)],
    ]

    land_fill = (232, 220, 192)
    land_edge = (22, 34, 52)
    for poly in continents:
        pts = [lonlat_to_xy(lon, lat, W3, H3) for lon, lat in poly]
        d.polygon(pts, fill=land_fill, outline=land_edge, width=3)

    # Subtle Paris-Haiti arc (#10) with destination marker in Caribbean and El Niño band (#2)
    px10, py10 = lonlat_to_xy(3.5, 47.0, W3, H3)
    hx10, hy10 = lonlat_to_xy(-72.3, 18.5, W3, H3)
    d.line([(px10, py10), ((px10 + hx10) // 2, min(py10, hy10) - 24), (hx10, hy10)], fill=(235, 194, 110, 220), width=4)
    d.ellipse((hx10 - 9, hy10 - 9, hx10 + 9, hy10 + 9), fill=(235, 194, 110), outline=(20, 24, 32), width=2)

    ex_l, ey_l = lonlat_to_xy(-165, 0, W3, H3)
    ex_r, ey_r = lonlat_to_xy(-95, 0, W3, H3)
    d.rounded_rectangle((ex_l, ey_l - 12, ex_r, ey_r + 12), radius=10, fill=(214, 72, 42, 130), outline=(255, 198, 120, 180), width=2)

    # Numbered pins 1-12 with slight display offsets where Europe/Mideast cluster
    pin_font = load_font("segoeuib.ttf", 22)
    pins = [
        (1, 30.5, 50.4, (14, -4), CRIMSON),      # Kyiv
        (2, -135.0, 0.0, (0, 0), AMBER_TAG),     # Equatorial Pacific El Niño
        (3, 116.4, 39.9, (0, 0), CRIMSON),       # Beijing
        (4, -17.0, 18.1, (-8, 0), NAVY_TAG),     # Mauritania
        (5, -66.9, 10.5, (-8, 0), TEAL_TAG),     # Caracas
        (6, -77.0, 38.9, (0, 0), EMERALD_TAG),   # Washington DC
        (7, 87.5, 29.0, (12, -12), AMBER_TAG),   # Nepal
        (8, 47.5, 21.5, (14, 12), CRIMSON),      # Riyadh
        (9, 75.5, 23.0, (-12, 12), AMBER_TAG),   # India
        (10, 3.5, 47.0, (-10, -4), NAVY_TAG),    # Paris (France-Haiti)
        (11, 128.5, 35.5, (14, 10), TEAL_TAG),   # Seoul
        (12, 35.0, 32.0, (-6, -4), CRIMSON),     # Gaza / Hormuz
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
# Front Page Composition (V2)
# ---------------------------------------------------------------------------

def draw_feature_card(
    canvas: Image.Image,
    d: ImageDraw.ImageDraw,
    x: int,
    y: int,
    cw: int,
    ch: int,
    art_h: int,
    art_img: Image.Image,
    pill_txt: str,
    pill_col: tuple[int, int, int],
    head: str,
    deck: str,
    f_pill: ImageFont.FreeTypeFont,
    f_head: ImageFont.FreeTypeFont,
    f_deck: ImageFont.FreeTypeFont,
) -> None:
    d.rectangle((x, y, x + cw - 1, y + ch - 1), fill=CARD_CREAM, outline=INK_DARK, width=1)
    canvas.paste(art_img, (x + 1, y + 1))
    d.line([(x, y + art_h + 1), (x + cw - 1, y + art_h + 1)], fill=INK_DARK, width=1)
    draw_pill(d, x + 6, y + 6, pill_txt, pill_col, f_pill, pad_x=6, pad_y=2)

    tx = x + 9
    max_tw = cw - 18
    hb = d.textbbox((0, 0), head, font=f_head)
    if (hb[2] - hb[0]) > max_tw:
        raise ValueError(f"Card headline overflow: {head!r} ({hb[2]-hb[0]} > {max_tw})")
    hy_cur = y + art_h + 9
    d.text((tx - hb[0], hy_cur - hb[1]), head, font=f_head, fill=INK_DARK)

    dy_cur = hy_cur + 21
    d_lines = wrap_lines(d, deck, f_deck, max_tw)
    if len(d_lines) > 2:
        raise ValueError(f"Card deck > 2 lines: {deck!r} -> {d_lines}")
    for dl in d_lines:
        db = d.textbbox((0, 0), dl, font=f_deck)
        d.text((tx - db[0], dy_cur - db[1]), dl, font=f_deck, fill=INK_SLATE)
        dy_cur += 16


def build() -> None:
    canvas = Image.new("RGB", (W, H), BG_IVORY)
    d = ImageDraw.Draw(canvas)

    # Fonts
    f_mast = load_font("georgiab.ttf", 40)
    f_stamp = load_font("segoeuib.ttf", 11)
    f_date = load_font("segoeuib.ttf", 21)
    f_date_sub = load_font("segoeuib.ttf", 10)

    f_pill = load_font("segoeuib.ttf", 10)
    f_hero_h = load_font("georgiab.ttf", 19)
    f_hero_s = load_font("segoeuib.ttf", 12)
    f_callout = load_font("segoeuib.ttf", 14)

    f_card_h = load_font("georgiab.ttf", 15)
    f_card_s = load_font("segoeui.ttf", 12)

    f_brief_hdr = load_font("segoeuib.ttf", 12)
    f_brief_lead = load_font("segoeuib.ttf", 11)
    f_brief_body = load_font("segoeui.ttf", 11)

    # 1. BAND 1: MASTHEAD (y: 0..84)
    d.rectangle((0, 0, W, 54), fill=NAVY_MAST)
    d.line([(0, 3), (W, 3)], fill=GOLD_ACCENT, width=2)
    d.line([(0, 52), (W, 52)], fill=GOLD_ACCENT, width=1)

    title = "WORLD NEWS"
    tb = d.textbbox((0, 0), title, font=f_mast)
    tw, th = tb[2] - tb[0], tb[3] - tb[1]
    d.text(((W - tw) // 2 - tb[0], (54 - th) // 2 - tb[1] - 1), title, font=f_mast, fill=(255, 255, 255))

    d.text((16, 21), "6 CONTINENTS · 12 REGIONS", font=f_stamp, fill=GOLD_ACCENT)
    r_stamp = "30 SOURCED STORIES · 12 SCENES"
    rb = d.textbbox((0, 0), r_stamp, font=f_stamp)
    d.text((W - 16 - (rb[2] - rb[0]), 21), r_stamp, font=f_stamp, fill=GOLD_ACCENT)

    # Date banner (y: 54..84)
    d.rectangle((0, 54, W, 84), fill=CRIMSON)
    date_txt = "THURSDAY, 3 DECEMBER 2026"
    db = d.textbbox((0, 0), date_txt, font=f_date)
    dw, dh = db[2] - db[0], db[3] - db[1]
    d.text(((W - dw) // 2 - db[0], 54 + (30 - dh) // 2 - db[1] - 1), date_txt, font=f_date, fill=(255, 255, 255))
    d.text((16, 63), "00:00–23:59 UTC", font=f_date_sub, fill=(255, 224, 220))
    ed_r = "DAILY WORLD EDITION"
    erb = d.textbbox((0, 0), ed_r, font=f_date_sub)
    d.text((W - 16 - (erb[2] - erb[0]), 63), ed_r, font=f_date_sub, fill=(255, 224, 220))

    # 2. BAND 2: TWIN AI-ILLUSTRATED HERO PANELS (y: 90..312)
    hero_specs = [
        {
            "x": 10,
            "img": WORK_PANELS / "p1_kyiv.jpg",
            "focus_y": 0.48,
            "pill": ("1 · EUROPE · WAR", CRIMSON),
            "head": "Kyiv Mall Hit in Wave of Russian Strikes",
            "sub": "4 killed, 26 wounded at Oasis mall; 3-day toll hits 33+ (UN/AP)",
            "callout": None,
        },
        {
            "x": 518,
            "img": WORK_PANELS / "p2_climate.jpg",
            "focus_y": 0.46,
            "pill": ("2 · GLOBAL · CLIMATE", AMBER_TAG),
            "head": "November First Month Past +2°C Threshold",
            "sub": "Copernicus: +2.05°C vs pre-industrial; WMO warns record El Niño",
            "callout": "+2.05°C",
        },
    ]

    hw, hh, hy = 496, 222, 90
    scrim = draw_vertical_gradient(hw, int(hh * 0.48), (10, 14, 22, 0), (10, 14, 22, 236))

    for hs in hero_specs:
        src_im = Image.open(hs["img"]).convert("RGB")
        panel = cover_crop(src_im, hw, hh, focus_y=hs["focus_y"]).convert("RGBA")
        panel.alpha_composite(scrim, (0, hh - scrim.height))
        canvas.paste(panel.convert("RGB"), (hs["x"], hy))
        d.rectangle((hs["x"], hy, hs["x"] + hw - 1, hy + hh - 1), outline=INK_DARK, width=2)
        draw_pill(d, hs["x"] + 10, hy + 9, hs["pill"][0], hs["pill"][1], f_pill)

        if hs["callout"]:
            cb = d.textbbox((0, 0), hs["callout"], font=f_callout)
            cw_t, ch_t = cb[2] - cb[0], cb[3] - cb[1]
            cx, cy = hs["x"] + hw - cw_t - 122, hy + 82
            d.rounded_rectangle((cx - 7, cy - 3, cx + cw_t + 8, cy + ch_t + 6), radius=4, fill=(255, 255, 255), outline=CRIMSON, width=2)
            d.line([(cx + cw_t + 8, cy + ch_t // 2 + 1), (cx + cw_t + 26, cy + ch_t // 2 + 1)], fill=(255, 255, 255), width=2)
            d.text((cx - cb[0], cy - cb[1]), hs["callout"], font=f_callout, fill=CRIMSON)

        tx = hs["x"] + 12
        hb = d.textbbox((0, 0), hs["head"], font=f_hero_h)
        sb = d.textbbox((0, 0), hs["sub"], font=f_hero_s)
        d.text((tx - hb[0], hy + hh - 50 - hb[1]), hs["head"], font=f_hero_h, fill=(255, 255, 255))
        d.text((tx - sb[0], hy + hh - 24 - sb[1]), hs["sub"], font=f_hero_s, fill=(232, 228, 218))

    # 3. BAND 3: ROW OF 4 VECTOR FEATURE CARDS (y: 320..500)
    cw4 = 244
    xs4 = [10, 263, 517, 770]
    row3_cards = [
        (render_beijing_vector, ("3 · EAST ASIA", CRIMSON), "Kim Ends Beijing Visit", "Wraps Dec 1–3 historic state trip meeting Xi Jinping (AP)"),
        (render_mauritania_vector, ("4 · AFRICA", NAVY_TAG), "220+ Dead Off Mauritania", "Migrant boat from Senegal capsizes en route to Spain (IOM)"),
        (render_venezuela_vector, ("5 · AMERICAS", TEAL_TAG), "González Returns Home", "Opposition leader ends 2-yr exile in Caracas (Al Jazeera)"),
        (render_nvidia_vector, ("6 · U.S. TECH", EMERALD_TAG), "Nvidia CEO Grilled in Senate", "Jensen Huang pressed on China AI chip exports (AP/WaPo)"),
    ]
    for idx, (fn, (ptxt, pcol), head, deck) in enumerate(row3_cards):
        art = fn(cw4 - 2, 102)
        draw_feature_card(canvas, d, xs4[idx], 320, cw4, 180, 102, art, ptxt, pcol, head, deck, f_pill, f_card_h, f_card_s)

    # 4. BAND 4: EDITORIAL WORLD MAP (x: 10..507) + 2 VECTOR FEATURE CARDS (y: 508..688)
    mx, my, mw, mh = 10, 508, 497, 180
    map_img = render_world_map(mw - 2, mh - 2)
    canvas.paste(map_img, (mx + 1, my + 1))
    d.rectangle((mx, my, mx + mw - 1, my + mh - 1), outline=INK_DARK, width=1)
    draw_pill(d, mx + 8, my + 7, "WORLD DISPATCH MAP · 3 DEC 2026", NAVY_MAST, f_pill, pad_x=7, pad_y=2)
    d.rectangle((mx + 1, my + mh - 19, mx + mw - 2, my + mh - 2), fill=(14, 23, 36))
    m_foot = "PINS 1–12 LINKED TO ILLUSTRATED SCENES · 6 CONTINENTS"
    mfb = d.textbbox((0, 0), m_foot, font=f_pill)
    d.text((mx + (mw - (mfb[2] - mfb[0])) // 2 - mfb[0], my + mh - 16 - mfb[1]), m_foot, font=f_pill, fill=GOLD_ACCENT)

    row4_cards = [
        (517, render_nepal_vector, ("7 · SOUTH ASIA", AMBER_TAG), "Nepal Declares 3,915 Dead", "Aug. glacier-collapse flood toll passes 5,000 (CNN)"),
        (770, render_riyadh_vector, ("8 · MIDEAST", CRIMSON), "Houthis Strike Saudi Sites", "Riyadh tower hit; 4 Syrian officers killed (Indep.)"),
    ]
    for cx, fn, (ptxt, pcol), head, deck in row4_cards:
        art = fn(cw4 - 2, 102)
        draw_feature_card(canvas, d, cx, 508, cw4, 180, 102, art, ptxt, pcol, head, deck, f_pill, f_card_h, f_card_s)

    # 5. BAND 5: ROW OF 4 VECTOR FEATURE CARDS (y: 696..856)
    row5_cards = [
        (render_india_vector, ("9 · INDIA", AMBER_TAG), "India Passes 850-Seat Bill", "Expands Lok Sabha with 33% women's quota (Hindu)"),
        (render_france_haiti_vector, ("10 · FRANCE–HAITI", NAVY_TAG), "France Votes 134–0 on Haiti", "Joint panel to review 1825 debt indemnity (Nat. Assem.)"),
        (render_korea_vector, ("11 · S. KOREA", TEAL_TAG), "Kim Keon Hee 5-Yr Term", "Supreme Court upholds ex-First Lady prison sentence"),
        (render_hormuz_gaza_vector, ("12 · MIDEAST", CRIMSON), "Gaza Force & Hormuz Mine", "500-troop Gaza plan; oil tanker burns in Hormuz (PBS)"),
    ]
    for idx, (fn, (ptxt, pcol), head, deck) in enumerate(row5_cards):
        art = fn(cw4 - 2, 86)
        draw_feature_card(canvas, d, xs4[idx], 696, cw4, 160, 86, art, ptxt, pcol, head, deck, f_pill, f_card_h, f_card_s)

    # 6. BAND 6: WORLD IN BRIEF (18 MORE VERIFIED STORIES) (y: 862..1016)
    bx, by, bw, bh = 10, 862, W - 20, 154
    d.rectangle((bx, by, bx + bw - 1, by + bh - 1), fill=BRIEF_BG, outline=INK_DARK, width=1)
    d.line([(bx, by + 2), (bx + bw - 1, by + 2)], fill=INK_DARK, width=2)
    d.line([(bx, by + 23), (bx + bw - 1, by + 23)], fill=RULE_MUTED, width=1)

    hdr = "WORLD IN BRIEF  ·  18 MORE VERIFIED STORIES  ·  3 DECEMBER 2026"
    hb = d.textbbox((0, 0), hdr, font=f_brief_hdr)
    d.text((bx + 10 - hb[0], by + 6 - hb[1]), hdr, font=f_brief_hdr, fill=CRIMSON)

    brief_cols = [
        [
            ("DENMARK:", "Joins France's nuclear deterrence pact"),
            ("NORWAY:", "Labour ousts Nobel Peace chair Frydnes (CNN)"),
            ("WEST BANK:", "Israel razes 6 outposts; Pope decries arson"),
            ("UK / BBC:", "Mideast bias review; levy debated (Guard.)"),
            ("EUROPE:", "2026 extreme weather cost €112B (ECB study)"),
            ("EU FUSION:", "JRC: EU leads research, US leads investment"),
        ],
        [
            ("BANGLADESH:", "Sylhet mall fire kills 1, injures 15"),
            ("SUDAN:", "Drone strikes CARE office in Nyala, Darfur"),
            ("LEBANON:", "Hezbollah protests flare over arms probe"),
            ("APAC / AUS:", "IBM–AWS AI hub; AU$1,500 visa fee begins"),
            ("CHINA:", "Extends 50-nation visa-free entry to 2028"),
            ("FIFA U-17:", "Brazil meets Morocco in Doha Round of 16"),
        ],
        [
            ("U.S. ENERGY:", "Trump signs permitting reform act (BAAJA)"),
            ("U.S.–CANADA:", "Officials near interim bilateral trade deal"),
            ("UBS REPORT:", "World billionaires top 3,000 (~$20T total)"),
            ("IMF OUTLOOK:", "Sees 3.1% global growth on AI boom"),
            ("UN CLIMATE:", "Stiell urges COP reset; IPCC AR7 budget set"),
            ("DIPLOMACY:", "US–EU China talks; S. Africa chairs IDEA"),
        ],
    ]

    col_w = bw // 3
    for ci, items in enumerate(brief_cols):
        col_x = bx + ci * col_w
        if ci > 0:
            d.line([(col_x, by + 26), (col_x, by + bh - 6)], fill=RULE_MUTED, width=1)
        max_col_tw = col_w - 20
        for ri, (lead, body) in enumerate(items):
            iy = by + 28 + ri * 21
            d.rectangle((col_x + 9, iy + 5, col_x + 13, iy + 9), fill=CRIMSON)
            lx = col_x + 17
            lb = d.textbbox((0, 0), lead + " ", font=f_brief_lead)
            lead_w = lb[2] - lb[0]
            bb = d.textbbox((0, 0), body, font=f_brief_body)
            total_w = lead_w + (bb[2] - bb[0])
            if total_w > max_col_tw:
                raise ValueError(f"Brief overflow col {ci} row {ri}: '{lead} {body}' ({total_w} > {max_col_tw})")
            d.text((lx, iy), lead, font=f_brief_lead, fill=INK_DARK)
            d.text((lx + lead_w, iy), body, font=f_brief_body, fill=INK_SLATE)

    # Subtle archival newsprint grain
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
