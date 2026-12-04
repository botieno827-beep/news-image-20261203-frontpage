"""Build the V6 1024x1024 zero-ticker 3-column broadsheet world news front page for Thursday, 3 December 2026.

V6 architecture engineered for 300px crystal legibility & unified painterly craft:
- Zero fine print anywhere (minimum body text size 14px Bold; card headlines 20px, hero 24px)
- Spacious 3-column 328x208 panels (#3-#9) + twin 498x266 AI heroes (#1-#2) + 666x210 wide 6-continent map
- Painterly borderless gouache shading (light/shadow planes, fBm cloud strata, volumetric sun shafts,
  harbor shimmer) across all procedural scenes #3-#9 — zero thick black cartoon outlines
- 13 universally clear, high-consequence, dated & sourced 3 December 2026 stories across all 6 continents
- Lossless RGB PNG output (<= 1,048,576 bytes) with ZERO paper grain over text
"""

import math
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parent
WORK_PANELS = ROOT.parent / "work" / "panels"
OUT_PNG = ROOT / "assets" / "entry.png"
OUT_JPG = ROOT / "assets" / "entry.jpg"
OUT_PREVIEW = ROOT.parent / "work" / "preview_300px_v6.png"

FONTS_DIR = Path(r"C:\Windows\Fonts")

W, H = 1024, 1024

# Editorial broadsheet palette
BG_IVORY = (244, 238, 226)
NAVY_MAST = (14, 23, 36)
INK_DARK = (16, 20, 28)
GOLD_ACCENT = (223, 185, 104)
GOLD_LIGHT = (242, 208, 124)
CRIMSON = (184, 29, 36)
AMBER_TAG = (196, 96, 20)
NAVY_TAG = (24, 58, 106)
TEAL_TAG = (16, 106, 106)
EMERALD_TAG = (18, 112, 70)


def load_font(name: str, size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(str(FONTS_DIR / name), size)


# ---------------------------------------------------------------------------
# Painterly (numpy + PIL) Texture & Volumetric Lighting Helpers
# Applied ONLY to artwork layers before scrims, pills, and typography
# ---------------------------------------------------------------------------

def fbm_noise(h: int, w: int, seed: int, octaves: tuple[int, ...] = (4, 8, 16, 32)) -> np.ndarray:
    """Deterministic multi-octave value noise normalized to [0.0, 1.0]."""
    rng = np.random.default_rng(seed)
    acc = np.zeros((h, w), dtype=np.float32)
    weight = 1.0
    total_w = 0.0
    for grid in octaves:
        gh = max(2, grid)
        gw = max(2, int(round(grid * (w / max(1, h)))))
        coarse = rng.random((gh, gw), dtype=np.float32)
        pil_c = Image.fromarray((coarse * 255.0).astype(np.uint8))
        up = np.asarray(pil_c.resize((w, h), Image.Resampling.BICUBIC), dtype=np.float32) / 255.0
        acc += up * weight
        total_w += weight
        weight *= 0.52
    acc /= max(1e-6, total_w)
    mn, mx = float(acc.min()), float(acc.max())
    if mx > mn:
        acc = (acc - mn) / (mx - mn)
    return acc


def apply_gouache_finish(
    img: Image.Image,
    seed: int,
    warm_strength: float = 9.0,
    brush_strength: float = 8.0,
    vignette: float = 0.13,
) -> Image.Image:
    """Give a clean procedural render organic gouache brushwork and soft studio lighting."""
    arr = np.asarray(img.convert("RGB"), dtype=np.float32)
    h, w, _ = arr.shape
    n1 = fbm_noise(h, w, seed, octaves=(5, 11, 22))
    n2 = fbm_noise(h, w, seed + 19, octaves=(14, 28, 46))

    brush = (n2 - 0.5) * brush_strength * 2.0 + (n1 - 0.5) * warm_strength
    arr[:, :, 0] += brush * 1.08
    arr[:, :, 1] += brush * 0.96
    arr[:, :, 2] += brush * 0.84

    if vignette > 0.0:
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
        nx = (xx - w * 0.5) / (w * 0.52)
        ny = (yy - h * 0.42) / (h * 0.58)
        dist = np.clip(nx * nx + ny * ny, 0.0, 1.4)
        factor = 1.0 - vignette * np.maximum(0.0, dist - 0.25)
        arr *= factor[:, :, None]

    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))


def add_cloud_layer(
    img: Image.Image,
    y_min_f: float,
    y_max_f: float,
    seed: int,
    tint: tuple[int, int, int] = (255, 224, 186),
    alpha_max: int = 80,
) -> None:
    """Overlay soft painted fBm cloud strata onto an RGBA image."""
    w, h = img.size
    noise = fbm_noise(h, w, seed, octaves=(3, 7, 15, 28))
    yy = np.linspace(0.0, 1.0, h, dtype=np.float32)[:, None]
    band = np.clip((yy - y_min_f) / max(0.05, (y_max_f - y_min_f)), 0.0, 1.0)
    envelope = np.sin(band * math.pi)
    mask = np.clip((noise - 0.43) * 2.2, 0.0, 1.0) * envelope
    alpha = (mask * alpha_max).astype(np.uint8)
    layer = np.zeros((h, w, 4), dtype=np.uint8)
    layer[:, :, 0] = tint[0]
    layer[:, :, 1] = tint[1]
    layer[:, :, 2] = tint[2]
    layer[:, :, 3] = alpha
    img.alpha_composite(Image.fromarray(layer))


def add_sun_shafts(
    img: Image.Image,
    origin_xy: tuple[float, float],
    target_xy: tuple[float, float],
    tint: tuple[int, int, int] = (255, 226, 158),
    alpha: int = 56,
    spread: float = 0.28,
) -> None:
    """Blend soft volumetric diagonal light shafts onto an RGBA image."""
    w, h = img.size
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    ox, oy = origin_xy[0] * w, origin_xy[1] * h
    tx, ty = target_xy[0] * w, target_xy[1] * h
    dx, dy = tx - ox, ty - oy
    norm = math.hypot(dx, dy) + 1e-6
    ux, uy = dx / norm, dy / norm
    vx, vy = xx - ox, yy - oy
    proj = vx * ux + vy * uy
    perp = np.abs(vx * (-uy) + vy * ux)
    width_at = np.maximum(24.0, proj * spread)
    in_cone = np.clip(1.0 - (perp / width_at) ** 2, 0.0, 1.0)
    fade = np.clip(proj / norm, 0.0, 1.2) * np.clip(1.3 - proj / (norm * 1.15), 0.0, 1.0)
    a = np.clip(in_cone * fade * alpha, 0.0, 255.0).astype(np.uint8)
    layer = np.zeros((h, w, 4), dtype=np.uint8)
    layer[:, :, 0] = tint[0]
    layer[:, :, 1] = tint[1]
    layer[:, :, 2] = tint[2]
    layer[:, :, 3] = a
    img.alpha_composite(Image.fromarray(layer))


def add_water_shimmer(
    img: Image.Image,
    y_start_f: float,
    y_end_f: float,
    x_center_f: float,
    seed: int,
    tint: tuple[int, int, int] = (255, 224, 148),
    alpha_max: int = 120,
) -> None:
    """Paint sparkling reflected horizon shimmer on water."""
    w, h = img.size
    noise = fbm_noise(h, w, seed, octaves=(10, 24, 48))
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    yf = yy / max(1.0, float(h))
    xf = xx / max(1.0, float(w))
    in_water = (yf >= y_start_f) & (yf <= y_end_f)
    dist_x = np.abs(xf - x_center_f)
    cone_w = 0.09 + (yf - y_start_f) * 0.45
    hor_fall = np.clip(1.0 - dist_x / cone_w, 0.0, 1.0)
    stripes = (np.sin(yy * 0.55 + noise * 6.0) * 0.5 + 0.5) * np.clip((noise - 0.34) * 1.8, 0.0, 1.0)
    alpha = np.where(in_water, hor_fall * stripes * alpha_max, 0.0).astype(np.uint8)
    layer = np.zeros((h, w, 4), dtype=np.uint8)
    layer[:, :, 0] = tint[0]
    layer[:, :, 1] = tint[1]
    layer[:, :, 2] = tint[2]
    layer[:, :, 3] = alpha
    img.alpha_composite(Image.fromarray(layer))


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
    t = np.linspace(0.0, 1.0, max(1, h), dtype=np.float32)[:, None]
    arr = np.zeros((h, w, 4), dtype=np.uint8)
    for c in range(4):
        col = top_rgba[c] + (bot_rgba[c] - top_rgba[c]) * t
        arr[:, :, c] = np.clip(np.broadcast_to(col, (h, w)), 0, 255).astype(np.uint8)
    return Image.fromarray(arr)


def add_glow(base: Image.Image, bbox: tuple[int, int, int, int], rgba: tuple[int, int, int, int], radius: int = 24) -> None:
    layer = Image.new("RGBA", base.size, (0, 0, 0, 0))
    ld = ImageDraw.Draw(layer, "RGBA")
    ld.ellipse(bbox, fill=rgba)
    layer = layer.filter(ImageFilter.GaussianBlur(radius=radius))
    base.alpha_composite(layer)


def draw_text_shadow(
    draw: ImageDraw.ImageDraw,
    pos: tuple[int, int],
    text: str,
    font: ImageFont.FreeTypeFont,
    fill: tuple[int, int, int] = (255, 255, 255),
    shadow: tuple[int, int, int] = (0, 0, 0),
    offset: tuple[int, int] = (1, 1),
) -> None:
    draw.text((pos[0] + offset[0], pos[1] + offset[1]), text, font=font, fill=shadow)
    draw.text(pos, text, font=font, fill=fill)


def draw_pill(
    draw: ImageDraw.ImageDraw,
    x: int,
    y: int,
    text: str,
    bg: tuple[int, int, int],
    font: ImageFont.FreeTypeFont,
    pad_x: int = 8,
    pad_y: int = 3,
) -> None:
    bbox = draw.textbbox((0, 0), text, font=font)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    rw, rh = tw + pad_x * 2, th + pad_y * 2 + 2
    draw.rounded_rectangle((x, y, x + rw, y + rh), radius=3, fill=bg)
    draw_text_shadow(
        draw,
        (x + pad_x - bbox[0], y + pad_y - bbox[1]),
        text,
        font=font,
        fill=(255, 255, 255),
        shadow=(10, 12, 16),
        offset=(1, 1),
    )


# ---------------------------------------------------------------------------
# 7 Borderless Painterly 3x-Supersampled Editorial Scenes (#3 - #9)
# Pure value-contrast & atmospheric perspective (no heavy dark outlines)
# ---------------------------------------------------------------------------

def render_mauritania_full(w: int, h: int) -> Image.Image:
    S = 3
    W3, H3 = w * S, h * S
    im = draw_vertical_gradient(W3, H3, (32, 58, 104, 255), (236, 146, 76, 255))
    add_glow(im, (int(W3 * 0.16), int(H3 * 0.10), int(W3 * 0.56), int(H3 * 0.52)), (255, 226, 142, 215), radius=32)
    add_cloud_layer(im, 0.05, 0.38, seed=411, tint=(255, 214, 158), alpha_max=76)
    d = ImageDraw.Draw(im, "RGBA")

    # Saharan dunes with lit crest and warm shaded slope (no dark outline)
    d.polygon(
        [(int(W3 * 0.52), int(H3 * 0.42)), (int(W3 * 0.76), int(H3 * 0.32)), (W3, int(H3 * 0.37)), (W3, int(H3 * 0.46)), (int(W3 * 0.48), int(H3 * 0.46))],
        fill=(232, 196, 142),
    )
    d.polygon(
        [(int(W3 * 0.76), int(H3 * 0.32)), (W3, int(H3 * 0.37)), (W3, int(H3 * 0.44)), (int(W3 * 0.66), int(H3 * 0.44))],
        fill=(184, 140, 94, 175),
    )

    # Rescue patrol ship + bright searchlight
    bx, by = int(W3 * 0.15), int(H3 * 0.40)
    d.polygon([(bx - 48, by + 10), (bx + 48, by + 10), (bx + 58, by - 6), (bx - 34, by - 6)], fill=(24, 34, 52))
    d.rectangle((bx - 18, by - 24, bx + 18, by - 6), fill=(244, 246, 250))
    d.rectangle((bx - 12, by - 20, bx + 12, by - 14), fill=(52, 82, 118))
    add_glow(im, (bx, by - 36, int(W3 * 0.80), int(H3 * 0.64)), (255, 246, 176, 105), radius=26)
    d = ImageDraw.Draw(im, "RGBA")
    d.polygon([(bx + 18, by - 15), (int(W3 * 0.78), int(H3 * 0.54)), (int(W3 * 0.44), int(H3 * 0.64))], fill=(255, 248, 190, 122))
    d.ellipse((bx + 10, by - 21, bx + 26, by - 7), fill=(255, 252, 218))

    # Ocean swells + capsized ochre pirogue with warm wood highlights
    wave_layers = [(0.42, (32, 74, 116), 11, 0.0), (0.52, (24, 56, 92), 13, 1.3), (0.64, (17, 42, 72), 14, 2.5), (0.78, (12, 28, 52), 12, 3.6)]
    for idx, (yf, col, amp, phase) in enumerate(wave_layers):
        pts = [(x, int(H3 * yf + math.sin(x / 66.0 + phase) * amp)) for x in range(0, W3 + 20, 18)]
        d.line(pts, fill=(220, 240, 254, 210), width=5)
        d.polygon(pts + [(W3, H3), (0, H3)], fill=col)
        if idx == 1:
            hx, hy = int(W3 * 0.58), int(H3 * 0.53)
            d.polygon(
                [(hx - 128, hy + 18), (hx - 78, hy - 34), (hx + 24, hy - 44), (hx + 116, hy - 10), (hx + 126, hy + 20)],
                fill=(196, 118, 58),
            )
            d.polygon(
                [(hx - 118, hy + 18), (hx - 76, hy - 22), (hx + 22, hy - 32), (hx + 104, hy - 4), (hx + 114, hy + 18)],
                fill=(146, 82, 38, 170),
            )
            d.line([(hx - 76, hy - 33), (hx + 24, hy - 43), (hx + 112, hy - 10)], fill=(255, 238, 190), width=7)
            for rx in [-50, -14, 22, 56, 86]:
                d.line([(hx + rx, hy - 26), (hx + rx + 8, hy + 12)], fill=(96, 52, 24), width=4)

    add_water_shimmer(im, 0.43, 0.72, 0.35, seed=414, tint=(255, 226, 154), alpha_max=115)
    out = im.convert("RGB").resize((w, h), Image.Resampling.LANCZOS)
    return apply_gouache_finish(out, seed=415, warm_strength=9.0, brush_strength=8.0, vignette=0.14)


def render_beijing_full(w: int, h: int) -> Image.Image:
    S = 3
    W3, H3 = w * S, h * S
    im = draw_vertical_gradient(W3, H3, (54, 14, 22, 255), (124, 28, 24, 255))
    add_glow(im, (int(W3 * 0.22), int(H3 * 0.12), int(W3 * 0.78), int(H3 * 0.68)), (244, 166, 70, 125), radius=36)
    d = ImageDraw.Draw(im, "RGBA")

    # Great Hall eaves & gold cornice
    d.polygon([(0, 0), (W3, 0), (W3, int(H3 * 0.16)), (0, int(H3 * 0.16))], fill=(80, 14, 20))
    d.rectangle((0, int(H3 * 0.15), W3, int(H3 * 0.20)), fill=(224, 180, 88))
    d.rectangle((0, int(H3 * 0.17), W3, int(H3 * 0.18)), fill=(250, 220, 136, 175))
    d.rectangle((0, int(H3 * 0.20), W3, int(H3 * 0.22)), fill=(30, 12, 16))

    # Shaded crimson columns (3D cylindrical volume, no harsh outline)
    for px_f in [0.05, 0.19, 0.75, 0.89]:
        px, pw = int(W3 * px_f), int(W3 * 0.064)
        d.rectangle((px, int(H3 * 0.22), px + pw, H3), fill=(138, 22, 26))
        d.rectangle((px + 4, int(H3 * 0.22), px + int(pw * 0.34), H3), fill=(214, 78, 60, 155))
        d.rectangle((px + int(pw * 0.70), int(H3 * 0.22), px + pw, H3), fill=(72, 10, 14, 170))

    # Deep crimson velvet drapery
    d.rectangle((int(W3 * 0.27), int(H3 * 0.22), int(W3 * 0.73), H3), fill=(108, 14, 20))
    for dx_f in range(28, 73, 5):
        dx = int(W3 * (dx_f / 100.0))
        d.rectangle((dx, int(H3 * 0.22), dx + 10, int(H3 * 0.80)), fill=(74, 10, 16, 125))
        d.line([(dx + 12, int(H3 * 0.22)), (dx + 12, int(H3 * 0.80))], fill=(172, 38, 38, 100), width=3)

    add_sun_shafts(im, (0.28, 0.08), (0.52, 0.72), tint=(255, 214, 134), alpha=48, spread=0.22)
    add_sun_shafts(im, (0.72, 0.08), (0.48, 0.72), tint=(255, 214, 134), alpha=44, spread=0.22)

    cx, cy = W3 // 2, int(H3 * 0.34)
    add_glow(im, (cx - 88, cy - 88, cx + 88, cy + 88), (255, 218, 114, 115), radius=26)
    d = ImageDraw.Draw(im, "RGBA")
    d.ellipse((cx - 50, cy - 50, cx + 50, cy + 50), fill=(230, 186, 90))
    d.ellipse((cx - 35, cy - 35, cx + 35, cy + 35), fill=(156, 24, 28), outline=(248, 214, 122), width=3)

    # Ceremonial flags
    for fx in [int(W3 * 0.33), int(W3 * 0.67)]:
        d.line([(fx, int(H3 * 0.23)), (fx, int(H3 * 0.80))], fill=(230, 190, 96), width=5)
        d.polygon([(fx, int(H3 * 0.24)), (fx - 10, int(H3 * 0.27)), (fx + 10, int(H3 * 0.27))], fill=(248, 212, 112))
        side = -1 if fx < cx else 1
        d.polygon(
            [(fx, int(H3 * 0.29)), (fx + side * 66, int(H3 * 0.34)), (fx + side * 46, int(H3 * 0.62)), (fx, int(H3 * 0.60))],
            fill=(206, 32, 38),
        )
        d.polygon(
            [(fx + side * 26, int(H3 * 0.31)), (fx + side * 52, int(H3 * 0.33)), (fx + side * 38, int(H3 * 0.61)), (fx + side * 18, int(H3 * 0.60))],
            fill=(152, 18, 24, 135),
        )

    # Palace lanterns
    for lx in [int(W3 * 0.14), int(W3 * 0.86)]:
        add_glow(im, (lx - 52, int(H3 * 0.23), lx + 52, int(H3 * 0.50)), (255, 206, 98, 135), radius=22)
        d = ImageDraw.Draw(im, "RGBA")
        d.line([(lx, int(H3 * 0.20)), (lx, int(H3 * 0.29))], fill=(230, 192, 104), width=4)
        d.ellipse((lx - 24, int(H3 * 0.29), lx + 24, int(H3 * 0.44)), fill=(244, 88, 48))
        d.ellipse((lx - 12, int(H3 * 0.32), lx + 12, int(H3 * 0.41)), fill=(255, 234, 136, 225))

    # Dais & rim-lit summit silhouettes
    d.rectangle((int(W3 * 0.26), int(H3 * 0.65), int(W3 * 0.74), int(H3 * 0.74)), fill=(164, 22, 26))
    for sx, dir_s in [(int(W3 * 0.42), 1), (int(W3 * 0.58), -1)]:
        d.ellipse((sx - 22, int(H3 * 0.39), sx + 22, int(H3 * 0.51)), fill=(20, 20, 26), outline=(244, 206, 128, 165), width=3)
        d.polygon([(sx - 40, int(H3 * 0.68)), (sx - 29, int(H3 * 0.51)), (sx + 29, int(H3 * 0.51)), (sx + 40, int(H3 * 0.68))], fill=(20, 20, 26))
        d.line([(sx + dir_s * 12, int(H3 * 0.55)), (cx, int(H3 * 0.58))], fill=(20, 20, 26), width=13)

    out = im.convert("RGB").resize((w, h), Image.Resampling.LANCZOS)
    return apply_gouache_finish(out, seed=313, warm_strength=8.0, brush_strength=7.0, vignette=0.14)


def render_venezuela_full(w: int, h: int) -> Image.Image:
    S = 3
    W3, H3 = w * S, h * S
    im = draw_vertical_gradient(W3, H3, (58, 134, 196, 255), (222, 232, 224, 255))
    add_glow(im, (int(W3 * 0.64), int(H3 * 0.04), int(W3 * 0.94), int(H3 * 0.34)), (255, 244, 194, 190), radius=26)
    add_cloud_layer(im, 0.04, 0.32, seed=511, tint=(255, 250, 238), alpha_max=82)
    d = ImageDraw.Draw(im, "RGBA")

    # Atmospheric-perspective Ávila mountain ridges (no outlines)
    d.polygon(
        [(0, int(H3 * 0.50)), (int(W3 * 0.20), int(H3 * 0.27)), (int(W3 * 0.40), int(H3 * 0.37)), (int(W3 * 0.62), int(H3 * 0.17)), (int(W3 * 0.84), int(H3 * 0.29)), (W3, int(H3 * 0.23)), (W3, int(H3 * 0.60)), (0, int(H3 * 0.60))],
        fill=(44, 88, 70),
    )
    d.polygon(
        [(0, int(H3 * 0.54)), (int(W3 * 0.30), int(H3 * 0.39)), (int(W3 * 0.56), int(H3 * 0.43)), (int(W3 * 0.88), int(H3 * 0.33)), (W3, int(H3 * 0.39)), (W3, int(H3 * 0.62)), (0, int(H3 * 0.62))],
        fill=(64, 118, 86),
    )
    add_sun_shafts(im, (0.82, 0.14), (0.35, 0.56), tint=(255, 242, 194), alpha=48, spread=0.35)
    d = ImageDraw.Draw(im, "RGBA")

    # Aircraft + shaded fuselage + boarding stairs
    d.polygon([(0, int(H3 * 0.21)), (int(W3 * 0.28), int(H3 * 0.24)), (int(W3 * 0.35), int(H3 * 0.31)), (int(W3 * 0.30), int(H3 * 0.37)), (0, int(H3 * 0.37))], fill=(246, 242, 234))
    d.polygon([(0, int(H3 * 0.32)), (int(W3 * 0.34), int(H3 * 0.32)), (int(W3 * 0.30), int(H3 * 0.37)), (0, int(H3 * 0.37))], fill=(208, 206, 200))
    d.rectangle((0, int(H3 * 0.28), int(W3 * 0.31), int(H3 * 0.31)), fill=(26, 74, 140))
    for s in range(6):
        sx, sy = int(W3 * 0.26) + s * 18, int(H3 * 0.36) + s * 13
        d.rectangle((sx, sy, sx + 32, sy + 10), fill=(210, 208, 198))
    d.line([(int(W3 * 0.27), int(H3 * 0.30)), (int(W3 * 0.44), int(H3 * 0.53))], fill=(52, 60, 72), width=4)

    px, py = int(W3 * 0.30), int(H3 * 0.29)
    d.ellipse((px - 12, py - 20, px + 12, py + 2), fill=(214, 174, 146))
    d.arc((px - 12, py - 22, px + 12, py - 4), 180, 360, fill=(240, 240, 244), width=6)
    d.polygon([(px - 18, py + 42), (px - 14, py + 4), (px + 14, py + 4), (px + 18, py + 42)], fill=(22, 32, 48))
    d.line([(px + 12, py + 9), (px + 30, py - 12)], fill=(22, 32, 48), width=8)

    d.rectangle((0, int(H3 * 0.58), W3, H3), fill=(38, 42, 50))
    for fx_f, fy_f, fw_f in [(0.52, 0.33, 0.14), (0.68, 0.26, 0.16), (0.83, 0.32, 0.14)]:
        fx, fy, fw, fh = int(W3 * fx_f), int(H3 * fy_f), int(W3 * fw_f), int(H3 * 0.18)
        d.line([(fx, fy), (fx, int(H3 * 0.70))], fill=(28, 28, 34), width=4)
        d.rectangle((fx, fy, fx + fw, fy + fh // 3), fill=(244, 200, 44))
        d.rectangle((fx, fy + fh // 3, fx + fw, fy + 2 * fh // 3), fill=(24, 66, 162))
        d.rectangle((fx, fy + 2 * fh // 3, fx + fw, fy + fh), fill=(208, 36, 44))
    for cx_i in range(int(W3 * 0.38), W3, 34):
        ch = 54 + ((cx_i * 17) % 24)
        by_c = int(H3 * 0.67)
        d.ellipse((cx_i - 10, by_c - ch - 18, cx_i + 10, by_c - ch + 2), fill=(20, 24, 32))
        d.polygon([(cx_i - 17, by_c), (cx_i - 11, by_c - ch), (cx_i + 11, by_c - ch), (cx_i + 17, by_c)], fill=(20, 24, 32))

    out = im.convert("RGB").resize((w, h), Image.Resampling.LANCZOS)
    return apply_gouache_finish(out, seed=515, warm_strength=8.0, brush_strength=7.0, vignette=0.12)


def render_nvidia_full(w: int, h: int) -> Image.Image:
    S = 3
    W3, H3 = w * S, h * S
    im = draw_vertical_gradient(W3, H3, (16, 28, 44, 255), (34, 58, 64, 255))
    add_glow(im, (int(W3 * 0.24), int(H3 * 0.10), int(W3 * 0.76), int(H3 * 0.60)), (68, 234, 150, 135), radius=30)
    add_sun_shafts(im, (0.50, 0.02), (0.50, 0.66), tint=(180, 248, 210), alpha=44, spread=0.30)
    d = ImageDraw.Draw(im, "RGBA")

    trace_col = (84, 234, 154, 145)
    for ty in [0.14, 0.27, 0.40, 0.53]:
        y = int(H3 * ty)
        d.line([(0, y), (int(W3 * 0.32), y), (int(W3 * 0.38), y - 16)], fill=trace_col, width=4)
        d.line([(W3, y), (int(W3 * 0.68), y), (int(W3 * 0.62), y - 16)], fill=trace_col, width=4)

    for cx_f in [0.10, 0.24, 0.76, 0.90]:
        cx = int(W3 * cx_f)
        d.rectangle((cx - 22, 0, cx + 22, int(H3 * 0.62)), fill=(224, 214, 192, 92))
        d.rectangle((cx - 10, 0, cx + 3, int(H3 * 0.62)), fill=(248, 240, 224, 62))

    dx, dy, ds = int(W3 * 0.50), int(H3 * 0.32), int(H3 * 0.20)
    d.rounded_rectangle((dx - ds, dy - ds, dx + ds, dy + ds), radius=14, fill=(14, 72, 50, 236), outline=(112, 244, 170), width=4)
    d.rounded_rectangle((dx - ds + 22, dy - ds + 22, dx + ds - 22, dy + ds - 22), radius=8, fill=(28, 122, 84))
    for off in range(-ds + 24, ds - 16, 24):
        d.line([(dx + off, dy - ds - 12), (dx + off, dy - ds)], fill=(232, 194, 106), width=4)
        d.line([(dx - ds - 12, dy + off), (dx - ds, dy + off)], fill=(232, 194, 106), width=4)
        d.line([(dx + ds, dy + off), (dx + ds + 12, dy + off)], fill=(232, 194, 106), width=4)

    wx, wy = W3 // 2, int(H3 * 0.44)
    d.ellipse((wx - 26, wy - 56, wx + 26, wy - 4), fill=(22, 24, 30), outline=(238, 230, 210, 175), width=3)
    d.polygon([(wx - 76, int(H3 * 0.68)), (wx - 48, wy), (wx + 48, wy), (wx + 76, int(H3 * 0.68))], fill=(18, 20, 26))
    d.polygon([(wx - 14, wy), (wx, wy + 38), (wx + 14, wy)], fill=(54, 58, 68))

    d.rectangle((0, int(H3 * 0.62), W3, H3), fill=(82, 38, 22))
    d.rectangle((0, int(H3 * 0.62), W3, int(H3 * 0.65)), fill=(146, 80, 48))
    for mx, lean in [(wx - 62, 22), (wx + 62, -22)]:
        d.rectangle((mx - 11, int(H3 * 0.60), mx + 11, int(H3 * 0.65)), fill=(28, 30, 36))
        d.line([(mx, int(H3 * 0.60)), (mx + lean, int(H3 * 0.48))], fill=(220, 202, 150), width=5)
        d.ellipse((mx + lean - 8, int(H3 * 0.46), mx + lean + 8, int(H3 * 0.50)), fill=(30, 32, 38))

    out = im.convert("RGB").resize((w, h), Image.Resampling.LANCZOS)
    return apply_gouache_finish(out, seed=616, warm_strength=7.0, brush_strength=7.0, vignette=0.14)


def render_riyadh_full(w: int, h: int) -> Image.Image:
    S = 3
    W3, H3 = w * S, h * S
    im = draw_vertical_gradient(W3, H3, (14, 24, 52, 255), (86, 56, 88, 255))
    add_glow(im, (int(W3 * 0.54), int(H3 * 0.12), int(W3 * 0.84), int(H3 * 0.44)), (248, 112, 52, 175), radius=28)
    add_cloud_layer(im, 0.08, 0.38, seed=811, tint=(184, 148, 168), alpha_max=50)
    d = ImageDraw.Draw(im, "RGBA")

    d.rectangle((0, int(H3 * 0.52), W3, H3), fill=(42, 32, 54))
    for tx_f, ty_f, tw_f in [(0.08, 0.42, 0.09), (0.21, 0.34, 0.10), (0.64, 0.30, 0.11), (0.78, 0.38, 0.10), (0.89, 0.44, 0.08)]:
        tx, ty, tw = int(W3 * tx_f), int(H3 * ty_f), int(W3 * tw_f)
        d.rectangle((tx, ty, tx + tw, H3), fill=(26, 30, 50))
        d.rectangle((tx, ty, tx + int(tw * 0.25), H3), fill=(44, 50, 78, 120))
        for wy in range(ty + 14, int(H3 * 0.70), 16):
            d.line([(tx + 8, wy), (tx + tw - 8, wy)], fill=(162, 190, 232, 115), width=3)

    sx, sy = int(W3 * 0.69), int(H3 * 0.34)
    for k, rad in enumerate([16, 22, 28, 34]):
        d.ellipse((sx + k * 20 - rad, sy - k * 12 - rad, sx + k * 20 + rad, sy - k * 12 + rad), fill=(140, 140, 154, 175 - k * 25))
    d.ellipse((sx - 11, sy - 9, sx + 11, sy + 13), fill=(250, 140, 52, 235))

    kx, kw, ky = int(W3 * 0.44), int(W3 * 0.16), int(H3 * 0.10)
    d.polygon([(kx - kw // 2, H3), (kx - int(kw * 0.36), ky), (kx + int(kw * 0.36), ky), (kx + kw // 2, H3)], fill=(52, 68, 102))
    d.polygon([(kx - kw // 2, H3), (kx - int(kw * 0.36), ky), (kx, ky), (kx - int(kw * 0.12), H3)], fill=(76, 98, 138, 135))
    cut_pts = [(int(kx + (-1.0 + 2.0 * (i / 20.0)) * (kw * 0.25)), int(ky + 88 - (1.0 - (-1.0 + 2.0 * (i / 20.0)) ** 2) * 76)) for i in range(21)]
    cut_pts.extend([(int(kx + kw * 0.25), ky + 12), (int(kx - kw * 0.25), ky + 12)])
    d.polygon(cut_pts, fill=(24, 28, 56))
    d.rectangle((int(kx - kw * 0.34), ky + 6, int(kx + kw * 0.34), ky + 15), fill=(220, 232, 252))

    pts = [(int(W3 * (0.14 + (i / 24.0) * 0.56)), int(H3 * (0.60 - math.sin((i / 24.0) * math.pi * 0.78) * 0.48))) for i in range(25)]
    d.line(pts, fill=(255, 228, 138, 245), width=7)
    d.line(pts, fill=(255, 255, 245), width=3)
    ix, iy = pts[-1]
    d.ellipse((ix - 34, iy - 34, ix + 34, iy + 34), fill=(248, 96, 48, 160))
    d.ellipse((ix - 15, iy - 15, ix + 15, iy + 15), fill=(255, 240, 162))

    out = im.convert("RGB").resize((w, h), Image.Resampling.LANCZOS)
    return apply_gouache_finish(out, seed=818, warm_strength=7.0, brush_strength=7.0, vignette=0.14)


def render_nepal_full(w: int, h: int) -> Image.Image:
    S = 3
    W3, H3 = w * S, h * S
    im = draw_vertical_gradient(W3, H3, (22, 36, 74, 255), (114, 136, 176, 255))
    add_glow(im, (int(W3 * 0.32), int(H3 * 0.04), int(W3 * 0.88), int(H3 * 0.36)), (250, 188, 128, 100), radius=30)
    add_cloud_layer(im, 0.32, 0.54, seed=711, tint=(216, 226, 244), alpha_max=76)
    d = ImageDraw.Draw(im, "RGBA")

    ridges = [
        [(0, int(H3 * 0.50)), (int(W3 * 0.14), int(H3 * 0.18)), (int(W3 * 0.22), int(H3 * 0.26)), (int(W3 * 0.34), int(H3 * 0.10)), (int(W3 * 0.48), int(H3 * 0.44))],
        [(int(W3 * 0.30), int(H3 * 0.48)), (int(W3 * 0.52), int(H3 * 0.06)), (int(W3 * 0.66), int(H3 * 0.26)), (int(W3 * 0.78), int(H3 * 0.46))],
        [(int(W3 * 0.60), int(H3 * 0.48)), (int(W3 * 0.82), int(H3 * 0.12)), (int(W3 * 0.91), int(H3 * 0.22)), (W3, int(H3 * 0.16)), (W3, int(H3 * 0.50))],
    ]
    for r in ridges:
        d.polygon(r, fill=(72, 94, 132))
    snow_polys = [
        [(int(W3 * 0.14), int(H3 * 0.18)), (int(W3 * 0.08), int(H3 * 0.30)), (int(W3 * 0.16), int(H3 * 0.27)), (int(W3 * 0.22), int(H3 * 0.26))],
        [(int(W3 * 0.34), int(H3 * 0.10)), (int(W3 * 0.27), int(H3 * 0.26)), (int(W3 * 0.35), int(H3 * 0.23)), (int(W3 * 0.40), int(H3 * 0.26))],
        [(int(W3 * 0.52), int(H3 * 0.06)), (int(W3 * 0.42), int(H3 * 0.25)), (int(W3 * 0.53), int(H3 * 0.21)), (int(W3 * 0.60), int(H3 * 0.24))],
        [(int(W3 * 0.82), int(H3 * 0.12)), (int(W3 * 0.73), int(H3 * 0.27)), (int(W3 * 0.83), int(H3 * 0.23)), (int(W3 * 0.90), int(H3 * 0.26))],
    ]
    for sp in snow_polys:
        d.polygon(sp, fill=(248, 246, 250))

    d.polygon([(0, int(H3 * 0.38)), (int(W3 * 0.38), int(H3 * 0.52)), (0, int(H3 * 0.68))], fill=(40, 52, 48))
    d.polygon([(W3, int(H3 * 0.36)), (int(W3 * 0.62), int(H3 * 0.52)), (W3, int(H3 * 0.68))], fill=(32, 44, 42))
    d.polygon([(int(W3 * 0.36), int(H3 * 0.48)), (int(W3 * 0.64), int(H3 * 0.48)), (int(W3 * 0.82), int(H3 * 0.80)), (int(W3 * 0.18), int(H3 * 0.80))], fill=(122, 96, 76))

    flag_cols = [(36, 98, 186), (244, 242, 234), (204, 46, 46), (38, 138, 76), (238, 186, 46)]
    rope_pts = [(int(W3 * (0.06 + (i / 12.0) * 0.88)), int(H3 * (0.28 + math.sin((i / 12.0) * math.pi) * 0.09))) for i in range(13)]
    d.line(rope_pts, fill=(32, 34, 42), width=3)
    for i in range(10):
        t = (i + 0.5) / 10.5
        fx, fy = int(W3 * (0.10 + t * 0.80)), int(H3 * (0.28 + math.sin(t * math.pi) * 0.09))
        d.polygon([(fx, fy), (fx + 32, fy + 2), (fx + 28, fy + 28), (fx - 3, fy + 26)], fill=flag_cols[i % 5])

    d.polygon([(0, int(H3 * 0.50)), (W3, int(H3 * 0.50)), (W3, H3), (0, H3)], fill=(18, 20, 26))
    for cx_f in [0.16, 0.27, 0.38, 0.50, 0.62, 0.73, 0.84]:
        cx, cy = int(W3 * cx_f), int(H3 * 0.53)
        add_glow(im, (cx - 36, cy - 36, cx + 36, cy + 16), (255, 210, 90, 185), radius=16)
        d = ImageDraw.Draw(im, "RGBA")
        d.polygon([(cx - 11, cy + 2), (cx + 11, cy + 2), (cx + 7, cy + 11), (cx - 7, cy + 11)], fill=(220, 172, 82))
        d.polygon([(cx, cy - 17), (cx + 6, cy - 2), (cx, cy + 2), (cx - 6, cy - 2)], fill=(255, 242, 156))

    out = im.convert("RGB").resize((w, h), Image.Resampling.LANCZOS)
    return apply_gouache_finish(out, seed=717, warm_strength=8.0, brush_strength=7.0, vignette=0.14)


def render_economy_apac_full(w: int, h: int) -> Image.Image:
    """Dusk financial skyline & Sydney Opera House harbor + golden growth trajectory (#9)."""
    S = 3
    W3, H3 = w * S, h * S
    im = draw_vertical_gradient(W3, H3, (20, 44, 82, 255), (222, 146, 86, 255))
    add_glow(im, (int(W3 * 0.36), int(H3 * 0.14), int(W3 * 0.84), int(H3 * 0.56)), (255, 214, 126, 145), radius=28)
    add_cloud_layer(im, 0.04, 0.34, seed=921, tint=(255, 218, 170), alpha_max=68)
    d = ImageDraw.Draw(im, "RGBA")

    # Distant harbor skyline on left (glass financial towers with lit golden windows)
    towers = [
        (0.06, 0.29, 0.09, (28, 44, 72)),
        (0.16, 0.24, 0.10, (34, 54, 86)),
        (0.27, 0.30, 0.09, (26, 40, 68)),
        (0.37, 0.25, 0.08, (36, 56, 88)),
    ]
    for tx_f, ty_f, tw_f, tcol in towers:
        tx, ty, tw = int(W3 * tx_f), int(H3 * ty_f), int(W3 * tw_f)
        d.rectangle((tx, ty, tx + tw, int(H3 * 0.54)), fill=tcol)
        d.rectangle((tx, ty, tx + int(tw * 0.28), int(H3 * 0.54)), fill=(62, 92, 134, 115))
        for wy in range(ty + 14, int(H3 * 0.50), 14):
            d.line([(tx + 8, wy), (tx + tw - 8, wy)], fill=(246, 212, 132, 125), width=3)

    # Harbor dark blue water band
    d.rectangle((0, int(H3 * 0.50), W3, H3), fill=(16, 38, 68))

    # Iconic illuminated white Sydney Opera House sails on right
    ox = int(W3 * 0.68)
    oy = int(H3 * 0.52)
    d.polygon([(ox - 160, oy), (ox + 170, oy), (ox + 150, oy + 16), (ox - 140, oy + 16)], fill=(66, 60, 56))
    sails = [
        [(ox - 130, oy), (ox - 68, oy - 118), (ox - 18, oy)],
        [(ox - 54, oy), (ox + 18, oy - 144), (ox + 72, oy)],
        [(ox + 34, oy), (ox + 96, oy - 102), (ox + 136, oy)],
        [(ox + 104, oy), (ox + 148, oy - 68), (ox + 170, oy)],
    ]
    for idx_s, s_poly in enumerate(sails):
        d.polygon(s_poly, fill=(244, 240, 232))
        # Shaded right inner face for architectural depth
        p0, p1, p2 = s_poly
        d.polygon([p1, p2, ((p0[0] + p2[0]) // 2 + 6, oy)], fill=(204, 198, 192, 175))

    # Golden upward global growth trajectory line + glow
    chart_pts = [
        (int(W3 * 0.08), int(H3 * 0.46)),
        (int(W3 * 0.24), int(H3 * 0.39)),
        (int(W3 * 0.40), int(H3 * 0.42)),
        (int(W3 * 0.58), int(H3 * 0.27)),
        (int(W3 * 0.74), int(H3 * 0.21)),
        (int(W3 * 0.90), int(H3 * 0.12)),
    ]
    add_glow(im, (int(W3 * 0.50), int(H3 * 0.04), int(W3 * 0.96), int(H3 * 0.34)), (255, 224, 118, 125), radius=24)
    d = ImageDraw.Draw(im, "RGBA")
    d.line(chart_pts, fill=(255, 214, 96, 235), width=8)
    for cx_p, cy_p in chart_pts:
        d.ellipse((cx_p - 8, cy_p - 8, cx_p + 8, cy_p + 8), fill=(255, 246, 196))

    add_water_shimmer(im, 0.52, 0.72, 0.66, seed=924, tint=(255, 222, 148), alpha_max=125)
    out = im.convert("RGB").resize((w, h), Image.Resampling.LANCZOS)
    return apply_gouache_finish(out, seed=925, warm_strength=8.0, brush_strength=7.0, vignette=0.14)


# ---------------------------------------------------------------------------
# Wide 666x210 World Dispatch Map (Pins 1-9 + Gold Bonus Diamonds)
# ---------------------------------------------------------------------------

def lonlat_to_xy(lon: float, lat: float, w: int, h: int) -> tuple[int, int]:
    x = int(round((lon + 180.0) / 360.0 * w))
    y = int(round((90.0 - lat) / 160.0 * h))
    return x, y


def render_world_map(w: int, h: int) -> Image.Image:
    S = 3
    W3, H3 = w * S, h * S
    im = draw_vertical_gradient(W3, H3, (18, 48, 82, 255), (12, 32, 58, 255))
    d = ImageDraw.Draw(im, "RGBA")

    grid_col = (50, 88, 128, 150)
    for lon in range(-150, 180, 30):
        gx, _ = lonlat_to_xy(lon, 0, W3, H3)
        d.line([(gx, 0), (gx, H3)], fill=grid_col, width=2)
    for lat in [-30, 0, 30, 60]:
        _, gy = lonlat_to_xy(0, lat, W3, H3)
        d.line([(0, gy), (W3, gy)], fill=(74, 118, 166, 185) if lat == 0 else grid_col, width=3 if lat == 0 else 2)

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

    coast_layer = Image.new("RGBA", (W3, H3), (0, 0, 0, 0))
    cd = ImageDraw.Draw(coast_layer, "RGBA")
    for poly in continents:
        pts = [lonlat_to_xy(lon, lat, W3, H3) for lon, lat in poly]
        cd.polygon(pts, fill=(84, 154, 208, 95))
    coast_layer = coast_layer.filter(ImageFilter.GaussianBlur(radius=16))
    im.alpha_composite(coast_layer)
    d = ImageDraw.Draw(im, "RGBA")

    land_fill = (240, 228, 200)
    land_edge = (18, 28, 44)
    for poly in continents:
        pts = [lonlat_to_xy(lon, lat, W3, H3) for lon, lat in poly]
        d.polygon(pts, fill=land_fill, outline=land_edge, width=3)

    # Equatorial Pacific El Niño heat band (#2)
    ex_l, ey_l = lonlat_to_xy(-165, 0, W3, H3)
    ex_r, ey_r = lonlat_to_xy(-95, 0, W3, H3)
    d.rounded_rectangle((ex_l, ey_l - 13, ex_r, ey_r + 13), radius=10, fill=(228, 74, 42, 165), outline=(255, 214, 134, 220), width=2)

    # Bonus verified 3 Dec markers: Denmark nuclear, Gaza/Hormuz, Doha U-17, Sudan Darfur
    for b_lon, b_lat in [(10.0, 56.0), (44.0, 29.0), (51.5, 25.3), (25.0, 12.0)]:
        bx_m, by_m = lonlat_to_xy(b_lon, b_lat, W3, H3)
        d.polygon([(bx_m, by_m - 12), (bx_m + 12, by_m), (bx_m, by_m + 12), (bx_m - 12, by_m)], fill=(242, 204, 98), outline=(20, 24, 32), width=2)

    pin_font = load_font("segoeuib.ttf", 28)
    pins = [
        (1, 30.5, 50.4, (0, 0), CRIMSON),
        (2, -135.0, 0.0, (0, 0), AMBER_TAG),
        (3, -17.0, 18.1, (-8, 0), NAVY_TAG),
        (4, 116.4, 39.9, (0, 0), CRIMSON),
        (5, -66.9, 10.5, (-8, 0), TEAL_TAG),
        (6, -77.0, 38.9, (0, 0), EMERALD_TAG),
        (7, 46.7, 24.7, (-4, 8), CRIMSON),
        (8, 85.3, 27.7, (0, 0), AMBER_TAG),
        (9, 146.0, -28.0, (0, -8), EMERALD_TAG),
    ]
    for num, lon, lat, (ox, oy), col in pins:
        px, py = lonlat_to_xy(lon, lat, W3, H3)
        px += ox
        py += oy
        r = 28
        d.ellipse((px - r - 5, py - r - 5, px + r + 5, py + r + 5), fill=(255, 255, 255))
        d.ellipse((px - r, py - r, px + r, py + r), fill=col, outline=(20, 24, 32), width=2)
        s = str(num)
        tb = d.textbbox((0, 0), s, font=pin_font)
        tw, th = tb[2] - tb[0], tb[3] - tb[1]
        d.text((px - tw // 2 - tb[0], py - th // 2 - tb[1] - 1), s, font=pin_font, fill=(255, 255, 255))

    return im.convert("RGB").resize((w, h), Image.Resampling.LANCZOS)


# ---------------------------------------------------------------------------
# Front Page Composition (V6 — 300px-Proof Zero-Ticker 3-Column Broadsheet)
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
    draw_pill(d, x + 9, y + 8, pill_txt, pill_col, f_pill, pad_x=8, pad_y=3)

    tx = x + 10
    max_tw = cw - 20
    hb = d.textbbox((0, 0), head, font=f_head)
    db = d.textbbox((0, 0), deck, font=f_deck)
    if (hb[2] - hb[0]) > max_tw:
        raise ValueError(f"Card headline overflow: {head!r} ({hb[2] - hb[0]} > {max_tw})")
    if (db[2] - db[0]) > max_tw:
        raise ValueError(f"Card deck overflow: {deck!r} ({db[2] - db[0]} > {max_tw})")

    draw_text_shadow(d, (tx - hb[0], y + ch - 52 - hb[1]), head, font=f_head, fill=(255, 255, 255))
    draw_text_shadow(d, (tx - db[0], y + ch - 24 - db[1]), deck, font=f_deck, fill=(244, 240, 230))


def build(smooth_heroes: bool = False) -> None:
    canvas = Image.new("RGB", (W, H), BG_IVORY)
    d = ImageDraw.Draw(canvas)

    # Zero-fine-print font ramp (>= 14px everywhere!)
    f_mast = load_font("georgiab.ttf", 44)
    f_stamp = load_font("segoeuib.ttf", 14)
    f_date = load_font("segoeuib.ttf", 26)
    f_date_sub = load_font("segoeuib.ttf", 14)

    f_pill = load_font("segoeuib.ttf", 14)
    f_hero_h = load_font("arialbd.ttf", 24)
    f_hero_s = load_font("segoeuib.ttf", 16)
    f_callout = load_font("segoeuib.ttf", 18)

    f_card_h = load_font("arialbd.ttf", 20)
    f_card_s = load_font("segoeuib.ttf", 15)
    f_map_foot = load_font("segoeuib.ttf", 14)

    # 1. BAND 1: MASTHEAD (y: 0..92)
    d.rectangle((0, 0, W, 54), fill=NAVY_MAST)
    d.line([(0, 2), (W, 2)], fill=GOLD_ACCENT, width=2)
    d.line([(0, 52), (W, 52)], fill=GOLD_ACCENT, width=1)

    title = "WORLD NEWS"
    tb = d.textbbox((0, 0), title, font=f_mast)
    tw, th = tb[2] - tb[0], tb[3] - tb[1]
    d.text(((W - tw) // 2 - tb[0], (54 - th) // 2 - tb[1] - 1), title, font=f_mast, fill=(255, 255, 255))

    d.text((14, 18), "6 CONTINENTS · ALL MAJOR BEATS", font=f_stamp, fill=GOLD_ACCENT)
    r_stamp = "13 VERIFIED STORIES · 3 DEC"
    rb = d.textbbox((0, 0), r_stamp, font=f_stamp)
    d.text((W - 14 - (rb[2] - rb[0]), 18), r_stamp, font=f_stamp, fill=GOLD_ACCENT)

    d.rectangle((0, 54, W, 92), fill=CRIMSON)
    date_txt = "THURSDAY, 3 DECEMBER 2026"
    db = d.textbbox((0, 0), date_txt, font=f_date)
    dw, dh = db[2] - db[0], db[3] - db[1]
    d.text(((W - dw) // 2 - db[0], 54 + (38 - dh) // 2 - db[1] - 1), date_txt, font=f_date, fill=(255, 255, 255))
    d.text((14, 64), "00:00–23:59 UTC", font=f_date_sub, fill=(255, 255, 255))
    ed_r = "WORLD EDITION"
    erb = d.textbbox((0, 0), ed_r, font=f_date_sub)
    d.text((W - 14 - (erb[2] - erb[0]), 64), ed_r, font=f_date_sub, fill=(255, 255, 255))

    # 2. BAND 2: TWIN AI HERO SCENES (#1-#2) (y: 100..366, h=266)
    hero_specs = [
        {
            "x": 10,
            "img": WORK_PANELS / "p1_kyiv.jpg",
            "focus_y": 0.45,
            "pill": ("1 · EUROPE · WAR", CRIMSON),
            "head": "Kyiv Mall Hit in Wave of Strikes",
            "sub": "4 dead, 26 hurt at Oasis mall; 3-day toll 33+ (UN/AP)",
            "callout": None,
        },
        {
            "x": 516,
            "img": WORK_PANELS / "p2_climate.jpg",
            "focus_y": 0.44,
            "pill": ("2 · GLOBAL · CLIMATE", AMBER_TAG),
            "head": "Nov. First Month Past +2°C",
            "sub": "Prelim. Copernicus +2.05°C; WMO warns El Niño",
            "callout": "+2.05°C",
        },
    ]

    hw, hh, hy = 498, 266, 100
    hero_scrim = draw_vertical_gradient(hw, int(hh * 0.44), (10, 14, 22, 0), (10, 14, 22, 246))

    for hs in hero_specs:
        src_im = Image.open(hs["img"]).convert("RGB")
        if smooth_heroes:
            src_im = src_im.filter(ImageFilter.MedianFilter(size=3))
        panel = cover_crop(src_im, hw, hh, focus_y=hs["focus_y"]).convert("RGBA")
        panel.alpha_composite(hero_scrim, (0, hh - hero_scrim.height))
        canvas.paste(panel.convert("RGB"), (hs["x"], hy))
        d.rectangle((hs["x"], hy, hs["x"] + hw - 1, hy + hh - 1), outline=INK_DARK, width=2)
        draw_pill(d, hs["x"] + 10, hy + 9, hs["pill"][0], hs["pill"][1], f_pill)

        if hs["callout"]:
            cb = d.textbbox((0, 0), hs["callout"], font=f_callout)
            cw_t, ch_t = cb[2] - cb[0], cb[3] - cb[1]
            cx, cy = hs["x"] + hw - cw_t - 138, hy + 102
            d.rounded_rectangle((cx - 8, cy - 4, cx + cw_t + 9, cy + ch_t + 7), radius=4, fill=(255, 255, 255), outline=CRIMSON, width=2)
            d.line([(cx + cw_t + 9, cy + ch_t // 2 + 1), (cx + cw_t + 28, cy + ch_t // 2 + 1)], fill=(255, 255, 255), width=2)
            d.text((cx - cb[0], cy - cb[1]), hs["callout"], font=f_callout, fill=CRIMSON)

        tx = hs["x"] + 12
        hb = d.textbbox((0, 0), hs["head"], font=f_hero_h)
        sb = d.textbbox((0, 0), hs["sub"], font=f_hero_s)
        draw_text_shadow(d, (tx - hb[0], hy + hh - 58 - hb[1]), hs["head"], font=f_hero_h, fill=(255, 255, 255))
        draw_text_shadow(d, (tx - sb[0], hy + hh - 26 - sb[1]), hs["sub"], font=f_hero_s, fill=(244, 240, 230))

    # 3. BAND 3: 3 LARGE PAINTERLY SCENES (#3-#5) (y: 374..582, h=208, w=328)
    cw3 = 328
    xs3 = [10, 348, 686]
    scrim_208 = draw_vertical_gradient(cw3, int(208 * 0.46), (10, 14, 22, 0), (10, 14, 22, 248))
    band3_cards = [
        (render_mauritania_full, ("3 · AFRICA · MIGRATION", NAVY_TAG), "220+ Dead Off Mauritania", "Senegal–Spain boat capsizes (IOM)"),
        (render_beijing_full, ("4 · EAST ASIA · DIPLOMACY", CRIMSON), "Kim Wraps Beijing Summit", "Dec 1–3 talks with Xi Jinping (AP)"),
        (render_venezuela_full, ("5 · AMERICAS · POLITICS", TEAL_TAG), "González Back in Caracas", "Exile ends amid crowds (Al Jazeera)"),
    ]
    for idx, (fn, (ptxt, pcol), head, deck) in enumerate(band3_cards):
        art = fn(cw3, 208)
        paste_full_bleed_card(canvas, d, xs3[idx], 374, cw3, 208, art, scrim_208, ptxt, pcol, head, deck, f_pill, f_card_h, f_card_s)

    # 4. BAND 4: 3 LARGE PAINTERLY SCENES (#6-#8) (y: 590..798, h=208, w=328)
    band4_cards = [
        (render_nvidia_full, ("6 · U.S. · TECH & TRADE", EMERALD_TAG), "Nvidia CEO Faces Senate", "3-hr China AI chip hearing (AP)"),
        (render_riyadh_full, ("7 · MIDEAST · SECURITY", CRIMSON), "Houthi Strikes Hit Saudi", "Riyadh hit; 4 Syrian dead (Ind.)"),
        (render_nepal_full, ("8 · SOUTH ASIA · DISASTER", AMBER_TAG), "Nepal Rules 3,915 Dead", "Dec 3 glacier-flood ruling (CNN)"),
    ]
    for idx, (fn, (ptxt, pcol), head, deck) in enumerate(band4_cards):
        art = fn(cw3, 208)
        paste_full_bleed_card(canvas, d, xs3[idx], 590, cw3, 208, art, scrim_208, ptxt, pcol, head, deck, f_pill, f_card_h, f_card_s)

    # 5. BAND 5: WIDE 6-CONTINENT MAP (x=10, w=666, h=210) + SCENE #9 (x=686, w=328, h=210) (y: 806..1016)
    mx, my, mw, mh = 10, 806, 666, 210
    map_img = render_world_map(mw - 2, mh - 2)
    canvas.paste(map_img, (mx + 1, my + 1))
    d.rectangle((mx, my, mx + mw - 1, my + mh - 1), outline=INK_DARK, width=1)
    draw_pill(d, mx + 9, my + 8, "WORLD DISPATCH MAP · 3 DEC 2026", NAVY_MAST, f_pill, pad_x=8, pad_y=3)

    d.rectangle((mx + 1, my + mh - 28, mx + mw - 2, my + mh - 2), fill=NAVY_MAST)
    d.line([(mx + 1, my + mh - 28), (mx + mw - 2, my + mh - 28)], fill=GOLD_ACCENT, width=1)
    m_foot = "ALSO 3 DEC: GAZA TROOP PLAN · HORMUZ TANKER · DENMARK NUCLEAR · U-17 WORLD CUP"
    mfb = d.textbbox((0, 0), m_foot, font=f_map_foot)
    if (mfb[2] - mfb[0]) > (mw - 16):
        raise ValueError(f"Map ribbon overflow: {mfb[2] - mfb[0]} > {mw - 16}")
    d.text((mx + (mw - (mfb[2] - mfb[0])) // 2 - mfb[0], my + mh - 23 - mfb[1]), m_foot, font=f_map_foot, fill=GOLD_LIGHT)

    scrim_210 = draw_vertical_gradient(cw3, int(210 * 0.46), (10, 14, 22, 0), (10, 14, 22, 248))
    art9 = render_economy_apac_full(cw3, 210)
    paste_full_bleed_card(
        canvas, d, 686, 806, cw3, 210, art9, scrim_210,
        "9 · ECONOMY & OCEANIA", EMERALD_TAG,
        "IMF 3.1% & APAC AI Hub", "3,000+ billionaires (UBS); Aus. AI",
        f_pill, f_card_h, f_card_s,
    )

    # Zero paper grain over text! Encode lossless PNG first.
    OUT_PNG.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(OUT_PNG, format="PNG", optimize=True, compress_level=9)
    png_bytes = OUT_PNG.stat().st_size

    chosen_img = canvas
    if png_bytes <= 1_048_576:
        if OUT_JPG.exists():
            OUT_JPG.unlink()
        print(f"Saved lossless PNG {OUT_PNG} ({png_bytes} bytes, {W}x{H})")
    else:
        print(f"Lossless PNG exceeded 1 MiB ({png_bytes} bytes); retrying with hero MedianFilter(3)...")
        if not smooth_heroes:
            build(smooth_heroes=True)
            return
        print(f"Still exceeded 1 MiB ({png_bytes} bytes); falling back to high-quality JPEG q=96...")
        OUT_PNG.unlink()
        chosen_img.save(OUT_JPG, format="JPEG", quality=96, optimize=True, progressive=False, subsampling=0)
        jpg_bytes = OUT_JPG.stat().st_size
        assert jpg_bytes <= 1_048_576, f"JPEG exceeds 1 MiB: {jpg_bytes}"
        print(f"Saved JPEG {OUT_JPG} ({jpg_bytes} bytes, {W}x{H})")

    OUT_PREVIEW.parent.mkdir(parents=True, exist_ok=True)
    preview = chosen_img.resize((300, 300), Image.Resampling.LANCZOS)
    preview.save(OUT_PREVIEW, format="PNG")
    print(f"Saved preview {OUT_PREVIEW} ({OUT_PREVIEW.stat().st_size} bytes)")


if __name__ == "__main__":
    build(smooth_heroes=False)
