"""Build the 1024x1024 illustrated world news front page for Thursday, 3 December 2026."""

import math
import random
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parent
WORK_PANELS = ROOT.parent / "work" / "panels"
OUT_IMG = ROOT / "assets" / "entry.jpg"
OUT_PREVIEW = ROOT.parent / "work" / "preview_300px.png"

FONTS_DIR = Path(r"C:\Windows\Fonts")

W, H = 1024, 1024

# Editorial broadsheet palette
BG_IVORY = (245, 240, 230)
CARD_CREAM = (251, 248, 241)
BRIEF_BG = (237, 230, 214)
NAVY_MAST = (15, 24, 38)
INK_DARK = (20, 25, 34)
INK_SLATE = (60, 68, 82)
GOLD_ACCENT = (200, 165, 99)
CRIMSON = (181, 31, 41)
AMBER_TAG = (196, 98, 22)
NAVY_TAG = (26, 61, 107)
TEAL_TAG = (18, 108, 108)
EMERALD_TAG = (20, 114, 72)
RULE_MUTED = (184, 173, 150)


def load_font(name: str, size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(str(FONTS_DIR / name), size)


def add_paper_grain(img: Image.Image, seed: int = 20261203, strength: int = 5) -> Image.Image:
    rng = random.Random(seed)
    w, h = img.size
    # Deterministic low-cost paper texture tiled from a 128x128 patch
    pw, ph = 128, 128
    patch = Image.new("RGB", (pw, ph))
    px = patch.load()
    for y in range(ph):
        for x in range(pw):
            delta = rng.randint(-strength, strength)
            px[x, y] = (128 + delta, 128 + delta, 128 + delta)
    # Softly blend with image
    grain = Image.new("RGB", (w, h))
    for gy in range(0, h, ph):
        for gx in range(0, w, pw):
            grain.paste(patch, (gx, gy))
    # Linear blend centered around 128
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


def draw_vertical_gradient(w: int, h: int, top_rgba: tuple[int, int, int, int], bot_rgba: tuple[int, int, int, int]) -> Image.Image:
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


def draw_pill(draw: ImageDraw.ImageDraw, x: int, y: int, text: str, bg: tuple[int, int, int], font: ImageFont.FreeTypeFont, pad_x: int = 8, pad_y: int = 4) -> None:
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
# 6 Supersampled (3x) Economist-style Editorial Vector Illustrations
# ---------------------------------------------------------------------------

def render_beijing_vector(w: int, h: int) -> Image.Image:
    S = 3
    W3, H3 = w * S, h * S
    im = draw_vertical_gradient(W3, H3, (46, 20, 28, 255), (128, 42, 34, 255))
    d = ImageDraw.Draw(im, "RGBA")

    # Warm dusk glow behind roof eaves
    d.ellipse((W3 * 0.2, H3 * 0.1, W3 * 0.8, H3 * 0.9), fill=(214, 128, 52, 70))

    # Great Hall crimson/gold eaves at top
    d.polygon([(0, 0), (W3, 0), (W3, int(H3 * 0.20)), (0, int(H3 * 0.20))], fill=(92, 18, 22))
    d.rectangle((0, int(H3 * 0.19), W3, int(H3 * 0.24)), fill=(208, 162, 76))
    d.rectangle((0, int(H3 * 0.24), W3, int(H3 * 0.27)), fill=(32, 16, 20))

    # Classical colonnade pillars
    pillar_xs = [0.06, 0.20, 0.75, 0.89]
    for px_f in pillar_xs:
        px = int(W3 * px_f)
        pw = int(W3 * 0.055)
        d.rectangle((px, int(H3 * 0.27), px + pw, H3), fill=(140, 26, 30), outline=(40, 12, 14), width=3)
        d.rectangle((px + 4, int(H3 * 0.27), px + int(pw * 0.35), H3), fill=(176, 44, 42, 130))

    # Central crimson velvet backdrop & gold emblem halo (no text)
    d.rectangle((int(W3 * 0.28), int(H3 * 0.27), int(W3 * 0.72), H3), fill=(116, 18, 24))
    cx, cy = W3 // 2, int(H3 * 0.48)
    d.ellipse((cx - 58, cy - 58, cx + 58, cy + 58), fill=(216, 170, 74), outline=(54, 18, 16), width=4)
    d.ellipse((cx - 42, cy - 42, cx + 42, cy + 42), fill=(150, 24, 28), outline=(235, 198, 108), width=3)

    # Ceremonial flags left & right of center
    for fx in [int(W3 * 0.34), int(W3 * 0.66)]:
        d.line([(fx, int(H3 * 0.30)), (fx, H3)], fill=(218, 178, 86), width=6)
        d.polygon([(fx, int(H3 * 0.31)), (fx - 12, int(H3 * 0.34)), (fx + 12, int(H3 * 0.34))], fill=(235, 198, 96))
        side = -1 if fx < cx else 1
        d.polygon(
            [(fx, int(H3 * 0.36)), (fx + side * 66, int(H3 * 0.42)), (fx + side * 46, int(H3 * 0.78)), (fx, int(H3 * 0.76))],
            fill=(186, 26, 32),
            outline=(46, 12, 14),
            width=3,
        )

    # Two warm hanging palace lanterns
    for lx in [int(W3 * 0.16), int(W3 * 0.84)]:
        d.line([(lx, int(H3 * 0.24)), (lx, int(H3 * 0.35))], fill=(224, 186, 98), width=4)
        d.ellipse((lx - 26, int(H3 * 0.35), lx + 26, int(H3 * 0.53)), fill=(232, 72, 42), outline=(44, 12, 12), width=3)
        d.ellipse((lx - 14, int(H3 * 0.39), lx + 14, int(H3 * 0.49)), fill=(255, 208, 104, 180))
        d.rectangle((lx - 14, int(H3 * 0.33), lx + 14, int(H3 * 0.36)), fill=(218, 174, 80))
        d.rectangle((lx - 14, int(H3 * 0.52), lx + 14, int(H3 * 0.55)), fill=(218, 174, 80))

    # Silhouetted summit table & two diplomats facing one another
    d.rectangle((int(W3 * 0.35), int(H3 * 0.78), int(W3 * 0.65), H3), fill=(26, 20, 24))
    for sx, dir_s in [(int(W3 * 0.43), 1), (int(W3 * 0.57), -1)]:
        d.ellipse((sx - 24, int(H3 * 0.52), sx + 24, int(H3 * 0.66)), fill=(24, 24, 30))
        d.polygon(
            [(sx - 42, int(H3 * 0.90)), (sx - 30, int(H3 * 0.66)), (sx + 30, int(H3 * 0.66)), (sx + 42, int(H3 * 0.90))],
            fill=(24, 24, 30),
        )
        # Extended handshake arm
        d.line([(sx + dir_s * 12, int(H3 * 0.71)), (cx, int(H3 * 0.74))], fill=(24, 24, 30), width=14)

    # Dark step foreground
    d.rectangle((0, int(H3 * 0.88), W3, H3), fill=(22, 16, 20, 230))
    return im.convert("RGB").resize((w, h), Image.Resampling.LANCZOS)


def render_mauritania_vector(w: int, h: int) -> Image.Image:
    S = 3
    W3, H3 = w * S, h * S
    im = draw_vertical_gradient(W3, H3, (22, 34, 58, 255), (56, 76, 102, 255))
    d = ImageDraw.Draw(im, "RGBA")

    # Storm cloud bands
    d.polygon([(0, 0), (W3, 0), (W3, int(H3 * 0.36)), (int(W3 * 0.55), int(H3 * 0.42)), (0, int(H3 * 0.30))], fill=(18, 26, 44, 190))

    # Distant pale Saharan/Mauritanian coastal dunes on right horizon
    d.polygon(
        [(int(W3 * 0.52), int(H3 * 0.54)), (int(W3 * 0.74), int(H3 * 0.47)), (W3, int(H3 * 0.50)), (W3, int(H3 * 0.58)), (int(W3 * 0.50), int(H3 * 0.58))],
        fill=(188, 160, 118),
    )

    # Patrol rescue boat silhouette on horizon left + golden searchlight cone
    bx, by = int(W3 * 0.16), int(H3 * 0.52)
    d.polygon([(bx - 42, by + 12), (bx + 42, by + 12), (bx + 54, by - 4), (bx - 30, by - 4)], fill=(20, 28, 40))
    d.rectangle((bx - 16, by - 22, bx + 18, by - 4), fill=(26, 36, 52))
    # Searchlight cone
    d.polygon(
        [(bx + 18, by - 16), (int(W3 * 0.72), int(H3 * 0.68)), (int(W3 * 0.54), int(H3 * 0.86))],
        fill=(248, 206, 110, 75),
    )
    d.ellipse((bx + 10, by - 22, bx + 26, by - 8), fill=(255, 232, 160))

    # Layered dark Atlantic ocean swells
    wave_layers = [
        (0.54, (24, 48, 78), 14, 0.0),
        (0.64, (19, 39, 66), 18, 1.3),
        (0.75, (14, 30, 52), 20, 2.5),
        (0.86, (10, 22, 40), 16, 3.6),
    ]
    for idx, (yf, col, amp, phase) in enumerate(wave_layers):
        pts = []
        for x in range(0, W3 + 24, 24):
            wy = int(H3 * yf + math.sin(x / 72.0 + phase) * amp)
            pts.append((x, wy))
        pts.extend([(W3, H3), (0, H3)])
        d.polygon(pts, fill=col)

        # Capsized wooden pirogue hull nestled between layer 1 and 2
        if idx == 1:
            hx, hy = int(W3 * 0.56), int(H3 * 0.68)
            d.polygon(
                [
                    (hx - 115, hy + 18),
                    (hx - 70, hy - 28),
                    (hx + 20, hy - 36),
                    (hx + 105, hy - 8),
                    (hx + 115, hy + 20),
                ],
                fill=(42, 30, 24),
                outline=(16, 14, 18),
                width=4,
            )
            # Hull keel rib highlight from searchlight
            d.line([(hx - 65, hy - 24), (hx + 20, hy - 32), (hx + 95, hy - 8)], fill=(214, 174, 108, 170), width=4)

    return im.convert("RGB").resize((w, h), Image.Resampling.LANCZOS)


def render_venezuela_vector(w: int, h: int) -> Image.Image:
    S = 3
    W3, H3 = w * S, h * S
    im = draw_vertical_gradient(W3, H3, (74, 142, 192, 255), (218, 228, 226, 255))
    d = ImageDraw.Draw(im, "RGBA")

    # Sun halo positioned cleanly away from top border and pill
    d.ellipse((int(W3 * 0.72), int(H3 * 0.08), int(W3 * 0.88), int(H3 * 0.34)), fill=(255, 242, 190, 130))

    # Ávila coastal mountains of Caracas
    d.polygon(
        [
            (0, int(H3 * 0.64)),
            (int(W3 * 0.20), int(H3 * 0.38)),
            (int(W3 * 0.40), int(H3 * 0.48)),
            (int(W3 * 0.62), int(H3 * 0.26)),
            (int(W3 * 0.84), int(H3 * 0.38)),
            (W3, int(H3 * 0.32)),
            (W3, int(H3 * 0.74)),
            (0, int(H3 * 0.74)),
        ],
        fill=(42, 84, 66),
        outline=(24, 48, 40),
        width=3,
    )
    d.polygon(
        [
            (0, int(H3 * 0.68)),
            (int(W3 * 0.30), int(H3 * 0.50)),
            (int(W3 * 0.56), int(H3 * 0.55)),
            (int(W3 * 0.88), int(H3 * 0.44)),
            (W3, int(H3 * 0.50)),
            (W3, int(H3 * 0.75)),
            (0, int(H3 * 0.75)),
        ],
        fill=(58, 108, 78),
    )

    # Jet nose/fuselage positioned below the top-left pill + boarding stairs
    d.polygon(
        [(0, int(H3 * 0.29)), (int(W3 * 0.28), int(H3 * 0.32)), (int(W3 * 0.34), int(H3 * 0.40)), (int(W3 * 0.30), int(H3 * 0.48)), (0, int(H3 * 0.48))],
        fill=(242, 238, 228),
        outline=(34, 44, 58),
        width=4,
    )
    d.rectangle((0, int(H3 * 0.37), int(W3 * 0.31), int(H3 * 0.40)), fill=(26, 72, 136))
    # Stairs leading down with crisp diagonal handrail
    for s in range(6):
        sx = int(W3 * 0.26) + s * 22
        sy = int(H3 * 0.46) + s * 18
        d.rectangle((sx, sy, sx + 34, sy + 14), fill=(198, 196, 188), outline=(34, 40, 48), width=3)
    d.line([(int(W3 * 0.27), int(H3 * 0.39)), (int(W3 * 0.44), int(H3 * 0.66))], fill=(48, 56, 68), width=5)

    # Returning statesman figure at top of stairs raising hand
    px, py = int(W3 * 0.30), int(H3 * 0.38)
    d.ellipse((px - 13, py - 22, px + 13, py + 4), fill=(214, 174, 146), outline=(24, 24, 30), width=3)
    d.arc((px - 13, py - 24, px + 13, py - 5), 180, 360, fill=(232, 232, 236), width=7)
    d.polygon([(px - 20, py + 52), (px - 15, py + 5), (px + 15, py + 5), (px + 20, py + 52)], fill=(22, 32, 48))
    d.line([(px + 13, py + 12), (px + 34, py - 14)], fill=(22, 32, 48), width=10)

    # Tarmac & cheering crowd silhouettes with yellow-blue-red flags
    d.rectangle((0, int(H3 * 0.72), W3, H3), fill=(48, 52, 60))
    flag_specs = [(0.52, 0.44, 0.14), (0.68, 0.36, 0.16), (0.83, 0.42, 0.14)]
    for fx_f, fy_f, fw_f in flag_specs:
        fx, fy, fw, fh = int(W3 * fx_f), int(H3 * fy_f), int(W3 * fw_f), int(H3 * 0.22)
        d.line([(fx, fy), (fx, int(H3 * 0.85))], fill=(30, 30, 36), width=5)
        d.rectangle((fx, fy, fx + fw, fy + fh // 3), fill=(238, 196, 38))
        d.rectangle((fx, fy + fh // 3, fx + fw, fy + 2 * fh // 3), fill=(24, 62, 152))
        d.rectangle((fx, fy + 2 * fh // 3, fx + fw, fy + fh), fill=(198, 34, 42))
        d.rectangle((fx, fy, fx + fw, fy + fh), outline=(28, 28, 34), width=3)

    # Crowd foreground silhouettes
    for cx_i in range(int(W3 * 0.40), W3, 42):
        ch = 72 + ((cx_i * 17) % 34)
        d.ellipse((cx_i - 14, H3 - ch - 26, cx_i + 14, H3 - ch + 2), fill=(24, 28, 36))
        d.polygon([(cx_i - 24, H3), (cx_i - 16, H3 - ch), (cx_i + 16, H3 - ch), (cx_i + 24, H3)], fill=(24, 28, 36))

    return im.convert("RGB").resize((w, h), Image.Resampling.LANCZOS)


def render_nvidia_vector(w: int, h: int) -> Image.Image:
    S = 3
    W3, H3 = w * S, h * S
    im = draw_vertical_gradient(W3, H3, (16, 26, 36, 255), (34, 52, 58, 255))
    d = ImageDraw.Draw(im, "RGBA")

    # Subtle glowing emerald circuit traces in background
    trace_col = (52, 196, 120, 110)
    for ty in [0.18, 0.34, 0.50, 0.66]:
        y = int(H3 * ty)
        d.line([(0, y), (int(W3 * 0.32), y), (int(W3 * 0.38), y - 24)], fill=trace_col, width=4)
        d.line([(W3, y), (int(W3 * 0.68), y), (int(W3 * 0.62), y - 24)], fill=trace_col, width=4)

    # Senate marble columns & curved dais backdrop
    for cx_f in [0.10, 0.24, 0.76, 0.90]:
        cx = int(W3 * cx_f)
        d.rectangle((cx - 26, 0, cx + 26, int(H3 * 0.72)), fill=(208, 198, 178, 55), outline=(228, 218, 196, 90), width=2)

    # Stylized glowing AI GPU silicon die behind witness figure
    dx, dy, ds = int(W3 * 0.50), int(H3 * 0.40), int(H3 * 0.26)
    d.rounded_rectangle((dx - ds, dy - ds, dx + ds, dy + ds), radius=16, fill=(14, 58, 42, 220), outline=(88, 224, 146), width=5)
    d.rounded_rectangle((dx - ds + 26, dy - ds + 26, dx + ds - 26, dy + ds - 26), radius=8, fill=(24, 96, 66), outline=(146, 244, 184), width=3)
    # Die pins
    for off in range(-ds + 28, ds - 20, 28):
        d.line([(dx + off, dy - ds - 16), (dx + off, dy - ds)], fill=(214, 180, 96), width=5)
        d.line([(dx - ds - 16, dy + off), (dx - ds, dy + off)], fill=(214, 180, 96), width=5)
        d.line([(dx + ds, dy + off), (dx + ds + 16, dy + off)], fill=(214, 180, 96), width=5)

    # Witness silhouette in black leather jacket at mahogany table
    wx, wy = W3 // 2, int(H3 * 0.54)
    d.ellipse((wx - 34, wy - 72, wx + 34, wy - 4), fill=(22, 24, 30), outline=(228, 220, 200, 140), width=3)
    d.polygon([(wx - 92, int(H3 * 0.84)), (wx - 58, wy), (wx + 58, wy), (wx + 92, int(H3 * 0.84))], fill=(18, 20, 26), outline=(72, 78, 90), width=3)
    # Lapels
    d.polygon([(wx - 16, wy), (wx, wy + 52), (wx + 16, wy)], fill=(48, 52, 62))

    # Mahogany witness table & dual gooseneck microphones
    d.rectangle((0, int(H3 * 0.78), W3, H3), fill=(76, 36, 22), outline=(26, 12, 8), width=4)
    d.rectangle((0, int(H3 * 0.78), W3, int(H3 * 0.81)), fill=(122, 66, 38))
    for mx, lean in [(wx - 68, 28), (wx + 68, -28)]:
        d.rectangle((mx - 14, int(H3 * 0.76), mx + 14, int(H3 * 0.82)), fill=(28, 30, 36))
        d.line([(mx, int(H3 * 0.76)), (mx + lean, int(H3 * 0.62))], fill=(198, 182, 134), width=6)
        d.ellipse((mx + lean - 10, int(H3 * 0.60), mx + lean + 10, int(H3 * 0.64)), fill=(30, 32, 38), outline=(218, 198, 140), width=3)

    return im.convert("RGB").resize((w, h), Image.Resampling.LANCZOS)


def render_nepal_vector(w: int, h: int) -> Image.Image:
    S = 3
    W3, H3 = w * S, h * S
    im = draw_vertical_gradient(W3, H3, (22, 34, 68, 255), (98, 118, 156, 255))
    d = ImageDraw.Draw(im, "RGBA")

    # Jagged Himalayan ridge with sunlit left facets & shaded right facets
    ridges = [
        [(0, int(H3 * 0.64)), (int(W3 * 0.14), int(H3 * 0.24)), (int(W3 * 0.22), int(H3 * 0.34)), (int(W3 * 0.34), int(H3 * 0.16)), (int(W3 * 0.48), int(H3 * 0.56))],
        [(int(W3 * 0.30), int(H3 * 0.60)), (int(W3 * 0.52), int(H3 * 0.10)), (int(W3 * 0.66), int(H3 * 0.34)), (int(W3 * 0.78), int(H3 * 0.58))],
        [(int(W3 * 0.60), int(H3 * 0.60)), (int(W3 * 0.82), int(H3 * 0.18)), (int(W3 * 0.91), int(H3 * 0.28)), (W3, int(H3 * 0.22)), (W3, int(H3 * 0.64))],
    ]
    for r in ridges:
        d.polygon(r, fill=(72, 92, 126), outline=(22, 28, 46), width=3)
    # Organic snow-capped upper faces
    snow_polys = [
        [(int(W3 * 0.14), int(H3 * 0.24)), (int(W3 * 0.08), int(H3 * 0.39)), (int(W3 * 0.16), int(H3 * 0.36)), (int(W3 * 0.22), int(H3 * 0.34))],
        [(int(W3 * 0.34), int(H3 * 0.16)), (int(W3 * 0.27), int(H3 * 0.34)), (int(W3 * 0.35), int(H3 * 0.30)), (int(W3 * 0.40), int(H3 * 0.34))],
        [(int(W3 * 0.52), int(H3 * 0.10)), (int(W3 * 0.42), int(H3 * 0.33)), (int(W3 * 0.53), int(H3 * 0.28)), (int(W3 * 0.60), int(H3 * 0.32))],
        [(int(W3 * 0.82), int(H3 * 0.18)), (int(W3 * 0.73), int(H3 * 0.36)), (int(W3 * 0.83), int(H3 * 0.31)), (int(W3 * 0.90), int(H3 * 0.35))],
    ]
    for sp in snow_polys:
        d.polygon(sp, fill=(238, 242, 248))

    # Valley gorge walls & rushing glacial flood river
    d.polygon([(0, int(H3 * 0.48)), (int(W3 * 0.38), int(H3 * 0.64)), (0, int(H3 * 0.84))], fill=(42, 54, 50))
    d.polygon([(W3, int(H3 * 0.46)), (int(W3 * 0.62), int(H3 * 0.64)), (W3, int(H3 * 0.84))], fill=(34, 46, 44))
    d.polygon([(int(W3 * 0.36), int(H3 * 0.60)), (int(W3 * 0.64), int(H3 * 0.60)), (int(W3 * 0.82), H3), (int(W3 * 0.18), H3)], fill=(122, 96, 76))

    # Catenary prayer-flag line across valley
    flag_cols = [(36, 98, 186), (242, 240, 232), (204, 46, 46), (38, 138, 76), (238, 186, 46)]
    rope_pts = []
    for i in range(13):
        t = i / 12.0
        rx = int(W3 * (0.06 + t * 0.88))
        ry = int(H3 * (0.36 + math.sin(t * math.pi) * 0.10))
        rope_pts.append((rx, ry))
    d.line(rope_pts, fill=(26, 26, 32), width=4)
    for i in range(10):
        t = (i + 0.5) / 10.5
        fx = int(W3 * (0.10 + t * 0.80))
        fy = int(H3 * (0.36 + math.sin(t * math.pi) * 0.10))
        col = flag_cols[i % len(flag_cols)]
        d.polygon([(fx, fy), (fx + 40, fy + 2), (fx + 34, fy + 36), (fx - 4, fy + 34)], fill=col, outline=(28, 28, 34), width=2)

    # Dark rocky riverbank foreground with glowing brass butter-lamp memorial flames
    d.polygon([(0, int(H3 * 0.78)), (W3, int(H3 * 0.78)), (W3, H3), (0, H3)], fill=(20, 22, 28))
    for cx_f in [0.16, 0.27, 0.38, 0.50, 0.62, 0.73, 0.84]:
        cx = int(W3 * cx_f)
        cy = int(H3 * 0.86) + ((cx * 7) % 14)
        d.ellipse((cx - 28, cy - 34, cx + 28, cy + 16), fill=(255, 188, 70, 80))
        # Brass bowl
        d.polygon([(cx - 14, cy + 2), (cx + 14, cy + 2), (cx + 8, cy + 16), (cx - 8, cy + 16)], fill=(198, 152, 68), outline=(40, 26, 12), width=2)
        # Teardrop candle flame
        d.polygon([(cx, cy - 22), (cx + 7, cy - 4), (cx, cy + 2), (cx - 7, cy - 4)], fill=(255, 228, 124))
        d.ellipse((cx - 3, cy - 10, cx + 3, cy - 1), fill=(255, 252, 220))

    return im.convert("RGB").resize((w, h), Image.Resampling.LANCZOS)


def render_riyadh_vector(w: int, h: int) -> Image.Image:
    S = 3
    W3, H3 = w * S, h * S
    im = draw_vertical_gradient(W3, H3, (14, 22, 46, 255), (68, 54, 86, 255))
    d = ImageDraw.Draw(im, "RGBA")

    # Warm dusk desert glow at horizon
    d.rectangle((0, int(H3 * 0.60), W3, H3), fill=(52, 40, 64))

    # Background skyscrapers (kept below top-left pill)
    towers = [(0.08, 0.52, 0.09), (0.21, 0.42, 0.10), (0.64, 0.36, 0.11), (0.78, 0.46, 0.10), (0.89, 0.54, 0.08)]
    for tx_f, ty_f, tw_f in towers:
        tx, ty, tw = int(W3 * tx_f), int(H3 * ty_f), int(W3 * tw_f)
        d.rectangle((tx, ty, tx + tw, H3), fill=(24, 28, 46), outline=(14, 16, 28), width=3)
        for wy in range(ty + 18, int(H3 * 0.88), 24):
            d.line([(tx + 10, wy), (tx + tw - 10, wy)], fill=(120, 144, 188, 75), width=4)

    # Smoke plume drifting from hit office tower on right
    sx, sy = int(W3 * 0.69), int(H3 * 0.42)
    for k, rad in enumerate([20, 28, 36, 42]):
        d.ellipse((sx + k * 24 - rad, sy - k * 15 - rad, sx + k * 24 + rad, sy - k * 15 + rad), fill=(116, 118, 132, 155 - k * 25))
    d.ellipse((sx - 12, sy - 10, sx + 12, sy + 14), fill=(242, 128, 48, 220))

    # Iconic Riyadh Kingdom Centre skyscraper with sleek tapered profile & tall parabolic skybridge void
    kx, kw, ky = int(W3 * 0.44), int(W3 * 0.15), int(H3 * 0.15)
    d.polygon(
        [(kx - kw // 2, H3), (kx - int(kw * 0.36), ky), (kx + int(kw * 0.36), ky), (kx + kw // 2, H3)],
        fill=(42, 54, 82),
        outline=(16, 20, 34),
        width=4,
    )
    # Inverted U/parabolic cutout filled with night sky color
    cut_pts = []
    for i in range(21):
        t = -1.0 + 2.0 * (i / 20.0)
        cx_p = int(kx + t * (kw * 0.25))
        cy_p = int(ky + 110 - (1.0 - t * t) * 95)
        cut_pts.append((cx_p, cy_p))
    cut_pts.append((int(kx + kw * 0.25), ky + 16))
    cut_pts.append((int(kx - kw * 0.25), ky + 16))
    d.polygon(cut_pts, fill=(24, 28, 56))
    # Horizontal skybridge truss across top of arch
    d.rectangle((int(kx - kw * 0.34), ky + 8, int(kx + kw * 0.34), ky + 20), fill=(198, 214, 240), outline=(22, 26, 44), width=2)

    # Glowing defensive interceptor arc across indigo sky meeting crimson burst
    pts = []
    for t_i in range(25):
        t = t_i / 24.0
        ax = int(W3 * (0.14 + t * 0.56))
        ay = int(H3 * (0.82 - math.sin(t * math.pi * 0.78) * 0.64))
        pts.append((ax, ay))
    d.line(pts, fill=(255, 222, 130, 230), width=7)
    d.line(pts, fill=(255, 255, 240), width=3)
    ix, iy = pts[-1]
    d.ellipse((ix - 36, iy - 36, ix + 36, iy + 36), fill=(242, 88, 46, 125))
    d.ellipse((ix - 16, iy - 16, ix + 16, iy + 16), fill=(255, 232, 148))

    d.rectangle((0, int(H3 * 0.88), W3, H3), fill=(18, 18, 28, 235))
    return im.convert("RGB").resize((w, h), Image.Resampling.LANCZOS)


# ---------------------------------------------------------------------------
# Front Page Composition
# ---------------------------------------------------------------------------

def build() -> None:
    canvas = Image.new("RGB", (W, H), BG_IVORY)
    d = ImageDraw.Draw(canvas)

    # Fonts
    f_mast = load_font("georgiab.ttf", 46)
    f_stamp = load_font("segoeuib.ttf", 13)
    f_date = load_font("segoeuib.ttf", 23)

    f_pill = load_font("segoeuib.ttf", 11)
    f_hero_h = load_font("georgiab.ttf", 21)
    f_hero_s = load_font("segoeuib.ttf", 13)
    f_callout = load_font("segoeuib.ttf", 15)

    f_card_h = load_font("georgiab.ttf", 17)
    f_card_s = load_font("segoeui.ttf", 13)

    f_brief_hdr = load_font("segoeuib.ttf", 13)
    f_brief_lead = load_font("segoeuib.ttf", 12)
    f_brief_body = load_font("segoeui.ttf", 12)

    # 1. MASTHEAD (y: 0..108)
    d.rectangle((0, 0, W, 70), fill=NAVY_MAST)
    d.line([(0, 4), (W, 4)], fill=GOLD_ACCENT, width=2)
    d.line([(0, 67), (W, 67)], fill=GOLD_ACCENT, width=2)

    title = "WORLD NEWS"
    tb = d.textbbox((0, 0), title, font=f_mast)
    tw, th = tb[2] - tb[0], tb[3] - tb[1]
    d.text(((W - tw) // 2 - tb[0], (70 - th) // 2 - tb[1] - 1), title, font=f_mast, fill=(255, 255, 255))

    d.text((20, 28), "6 CONTINENTS", font=f_stamp, fill=GOLD_ACCENT)
    r_stamp = "17 VERIFIED STORIES"
    rb = d.textbbox((0, 0), r_stamp, font=f_stamp)
    d.text((W - 20 - (rb[2] - rb[0]), 28), r_stamp, font=f_stamp, fill=GOLD_ACCENT)

    # Date banner (y: 72..106)
    d.rectangle((0, 72, W, 106), fill=CRIMSON)
    date_txt = "THURSDAY, 3 DECEMBER 2026"
    db = d.textbbox((0, 0), date_txt, font=f_date)
    dw, dh = db[2] - db[0], db[3] - db[1]
    d.text(((W - dw) // 2 - db[0], 72 + (34 - dh) // 2 - db[1] - 1), date_txt, font=f_date, fill=(255, 255, 255))

    # 2. ROW 1: TWO LEAD HERO ILLUSTRATED PANELS (y: 114..382)
    hero_specs = [
        {
            "x": 12,
            "img": WORK_PANELS / "p1_kyiv.jpg",
            "focus_y": 0.48,
            "pill": ("EUROPE · WAR", CRIMSON),
            "head": "Kyiv Mall Hit in Russian Strike",
            "sub": "4 killed, 26 wounded as daytime raids strike Ukraine",
            "callout": None,
        },
        {
            "x": 518,
            "img": WORK_PANELS / "p2_climate.jpg",
            "focus_y": 0.46,
            "pill": ("GLOBAL · CLIMATE", AMBER_TAG),
            "head": "November First Month Past +2°C",
            "sub": "Copernicus: +2.05°C above pre-industrial, fueled by El Niño",
            "callout": "+2.05°C",
        },
    ]

    hw, hh = 494, 268
    hy = 114
    scrim = draw_vertical_gradient(hw, int(hh * 0.46), (10, 14, 22, 0), (10, 14, 22, 232))

    for hs in hero_specs:
        src_im = Image.open(hs["img"]).convert("RGB")
        panel = cover_crop(src_im, hw, hh, focus_y=hs["focus_y"]).convert("RGBA")
        panel.alpha_composite(scrim, (0, hh - scrim.height))
        canvas.paste(panel.convert("RGB"), (hs["x"], hy))
        d.rectangle((hs["x"], hy, hs["x"] + hw - 1, hy + hh - 1), outline=INK_DARK, width=2)

        pill_txt, pill_col = hs["pill"]
        draw_pill(d, hs["x"] + 12, hy + 10, pill_txt, pill_col, f_pill)

        if hs["callout"]:
            cb = d.textbbox((0, 0), hs["callout"], font=f_callout)
            cw_t, ch_t = cb[2] - cb[0], cb[3] - cb[1]
            # Place badge cleanly to the left of the thermometer bulb/column with a pointer tick
            cx, cy = hs["x"] + hw - cw_t - 134, hy + 106
            d.rounded_rectangle((cx - 8, cy - 4, cx + cw_t + 9, cy + ch_t + 7), radius=4, fill=(255, 255, 255), outline=CRIMSON, width=2)
            d.line([(cx + cw_t + 9, cy + ch_t // 2 + 1), (cx + cw_t + 28, cy + ch_t // 2 + 1)], fill=(255, 255, 255), width=2)
            d.text((cx - cb[0], cy - cb[1]), hs["callout"], font=f_callout, fill=CRIMSON)

        # Headline & subhead on bottom scrim
        tx = hs["x"] + 14
        hb = d.textbbox((0, 0), hs["head"], font=f_hero_h)
        sb = d.textbbox((0, 0), hs["sub"], font=f_hero_s)
        d.text((tx - hb[0], hy + hh - 56 - hb[1]), hs["head"], font=f_hero_h, fill=(255, 255, 255))
        d.text((tx - sb[0], hy + hh - 26 - sb[1]), hs["sub"], font=f_hero_s, fill=(230, 226, 216))

    # 3. ROWS 2 & 3: SIX VECTOR-ILLUSTRATED STORY CARDS (y: 392..598, 608..814)
    cards = [
        {
            "pos": (12, 392),
            "render": render_beijing_vector,
            "pill": ("EAST ASIA · DIPLOMACY", CRIMSON),
            "head": "Kim Ends Beijing Visit",
            "deck": "First state trip to meet Xi Jinping wraps Dec 3",
        },
        {
            "pos": (349, 392),
            "render": render_mauritania_vector,
            "pill": ("AFRICA · DISASTER", NAVY_TAG),
            "head": "220+ Dead Off Mauritania",
            "deck": "Migrant boat capsizes en route to Canary Islands",
        },
        {
            "pos": (686, 392),
            "render": render_venezuela_vector,
            "pill": ("AMERICAS · POLITICS", TEAL_TAG),
            "head": "González Returns Home",
            "deck": "Opposition leader ends 2-yr exile in Caracas",
        },
        {
            "pos": (12, 608),
            "render": render_nvidia_vector,
            "pill": ("U.S. · TECH & TRADE", EMERALD_TAG),
            "head": "Nvidia CEO Grilled in Senate",
            "deck": "Jensen Huang pressed on China AI chip exports",
        },
        {
            "pos": (349, 608),
            "render": render_nepal_vector,
            "pill": ("SOUTH ASIA · DISASTER", AMBER_TAG),
            "head": "Nepal Declares 3,915 Dead",
            "deck": "Aug. glacier-collapse flood toll passes 5,000",
        },
        {
            "pos": (686, 608),
            "render": render_riyadh_vector,
            "pill": ("MIDDLE EAST · SECURITY", CRIMSON),
            "head": "Houthi Strikes Hit Saudi Sites",
            "deck": "Riyadh tower hit; 4 Syrian officers killed",
        },
    ]

    cw, ch = 326, 206
    art_h = 128
    for card in cards:
        cx, cy = card["pos"]
        d.rectangle((cx, cy, cx + cw - 1, cy + ch - 1), fill=CARD_CREAM, outline=INK_DARK, width=1)
        art = card["render"](cw - 2, art_h)
        canvas.paste(art, (cx + 1, cy + 1))
        d.line([(cx, cy + art_h + 1), (cx + cw - 1, cy + art_h + 1)], fill=INK_DARK, width=1)

        pill_txt, pill_col = card["pill"]
        draw_pill(d, cx + 8, cy + 8, pill_txt, pill_col, f_pill, pad_x=7, pad_y=3)

        # Caption area (y: cy + 130 .. cy + 205)
        tx = cx + 11
        max_tw = cw - 22
        h_lines = wrap_lines(d, card["head"], f_card_h, max_tw)
        hy_cur = cy + art_h + 12
        for hl in h_lines[:2]:
            hb = d.textbbox((0, 0), hl, font=f_card_h)
            d.text((tx - hb[0], hy_cur - hb[1]), hl, font=f_card_h, fill=INK_DARK)
            hy_cur += 22

        d_lines = wrap_lines(d, card["deck"], f_card_s, max_tw)
        dy_cur = hy_cur + 5
        for dl in d_lines[:2]:
            db2 = d.textbbox((0, 0), dl, font=f_card_s)
            d.text((tx - db2[0], dy_cur - db2[1]), dl, font=f_card_s, fill=INK_SLATE)
            dy_cur += 16

    # 4. ROW 4: WORLD IN BRIEF LEDGER (y: 824..1012)
    bx, by, bw, bh = 12, 824, W - 24, 188
    d.rectangle((bx, by, bx + bw - 1, by + bh - 1), fill=BRIEF_BG, outline=INK_DARK, width=1)
    d.line([(bx, by + 2), (bx + bw - 1, by + 2)], fill=INK_DARK, width=2)
    d.line([(bx, by + 26), (bx + bw - 1, by + 26)], fill=RULE_MUTED, width=1)

    hdr = "WORLD IN BRIEF  ·  AROUND THE GLOBE  ·  3 DECEMBER 2026"
    hb = d.textbbox((0, 0), hdr, font=f_brief_hdr)
    d.text((bx + 12 - hb[0], by + 7 - hb[1]), hdr, font=f_brief_hdr, fill=CRIMSON)

    brief_cols = [
        [
            ("INDIA:", "Parliament passes 850-seat Lok Sabha & 33% women's quota bills."),
            ("FRANCE–HAITI:", "Assembly votes 134–0 for panel on 1825 independence debt."),
            ("DENMARK:", "Signs pact joining France's nuclear deterrence framework."),
        ],
        [
            ("SOUTH KOREA:", "Supreme Court upholds 5-yr prison term for ex-First Lady Kim Keon Hee."),
            ("GLOBAL WEALTH:", "UBS: World billionaires top 3,000 (~$20T combined wealth)."),
            ("APAC / AUSTRALIA:", "IBM & AWS launch APAC AI hub; AU$1,500 onshore visa fee begins."),
        ],
        [
            ("U.S. ENERGY:", "Trump signs bipartisan energy permitting reform act (BAAJA)."),
            ("SUDAN & GAZA:", "Drone hits CARE Darfur hub; UN urges Gaza winter storm aid."),
            ("BRUSSELS & IMF:", "US–EU hold 8th China talks; IMF forecasts 3.1% global growth."),
        ],
    ]

    col_w = bw // 3
    for ci, items in enumerate(brief_cols):
        col_x = bx + ci * col_w
        if ci > 0:
            d.line([(col_x, by + 32), (col_x, by + bh - 8)], fill=RULE_MUTED, width=1)
        iy = by + 34
        pad_l = 12
        max_col_tw = col_w - 22
        for lead, body in items:
            # Draw bold lead-in on first line, then flow remaining words seamlessly
            lb = d.textbbox((0, 0), lead + " ", font=f_brief_lead)
            lead_w = lb[2] - lb[0]
            words = body.split()
            first_line_words: list[str] = []
            rest_words: list[str] = []
            cur = ""
            overflowed = False
            for w_tok in words:
                cand = f"{cur} {w_tok}".strip()
                cb = d.textbbox((0, 0), cand, font=f_brief_body)
                if not overflowed and (lead_w + (cb[2] - cb[0])) <= max_col_tw:
                    cur = cand
                    first_line_words.append(w_tok)
                else:
                    overflowed = True
                    rest_words.append(w_tok)

            # Bullet square + lead + first line remainder
            d.rectangle((col_x + pad_l, iy + 5, col_x + pad_l + 4, iy + 9), fill=CRIMSON)
            lx = col_x + pad_l + 8
            d.text((lx, iy), lead, font=f_brief_lead, fill=INK_DARK)
            if first_line_words:
                d.text((lx + lead_w, iy), " ".join(first_line_words), font=f_brief_body, fill=INK_SLATE)
            iy += 16

            if rest_words:
                for line in wrap_lines(d, " ".join(rest_words), f_brief_body, max_col_tw - 8)[:2]:
                    d.text((lx, iy), line, font=f_brief_body, fill=INK_SLATE)
                    iy += 16
            iy += 5

    # Subtle archival newsprint grain
    final_img = add_paper_grain(canvas, seed=20261203, strength=4)

    OUT_IMG.parent.mkdir(parents=True, exist_ok=True)
    final_img.save(OUT_IMG, format="JPEG", quality=92, optimize=True, progressive=False, subsampling=0)

    OUT_PREVIEW.parent.mkdir(parents=True, exist_ok=True)
    preview = final_img.resize((300, 300), Image.Resampling.LANCZOS)
    preview.save(OUT_PREVIEW, format="PNG")

    print(f"Saved {OUT_IMG} ({OUT_IMG.stat().st_size} bytes, {final_img.size[0]}x{final_img.size[1]})")
    print(f"Saved {OUT_PREVIEW} ({OUT_PREVIEW.stat().st_size} bytes)")


if __name__ == "__main__":
    build()
