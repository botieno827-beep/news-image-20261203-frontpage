"""Build the V5 1024x1024 painterly illustrated world news front page for Thursday, 3 December 2026.

V5 upgrades targeting Top-3 legibility & painterly craft:
- 300px-proof crisp bold typography (arialbd 17px headlines + segoeuib 14px decks & 14px bold
  dispatches) with drop shadow contrast and ZERO paper grain overlaid on text
- Lossless PNG output (<= 1,048,576 bytes) eliminating JPEG mosquito ringing around white text
- Museum-grade numpy + PIL painterly finish (fBm cloud strata, volumetric sun/spotlight shafts,
  water shimmer, gouache brushwork texture, coastal bathymetry glow) on scenes #3-#12 & map
- All 28 verified 3 December 2026 stories across 6 continents & 12 regions, zero contradictions
"""

import math
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parent
WORK_PANELS = ROOT.parent / "work" / "panels"
OUT_PNG = ROOT / "assets" / "entry.png"
OUT_JPG = ROOT / "assets" / "entry.jpg"
OUT_PREVIEW = ROOT.parent / "work" / "preview_300px_v5.png"

FONTS_DIR = Path(r"C:\Windows\Fonts")

W, H = 1024, 1024

# Editorial broadsheet palette
BG_IVORY = (244, 238, 226)
NAVY_MAST = (14, 23, 36)
NAVY_PANEL = (22, 38, 60)
INK_DARK = (16, 20, 28)
GOLD_ACCENT = (223, 185, 104)
GOLD_TICK = (240, 200, 110)
CRIMSON = (184, 29, 36)
AMBER_TAG = (196, 96, 20)
NAVY_TAG = (24, 58, 106)
TEAL_TAG = (16, 106, 106)
EMERALD_TAG = (18, 112, 70)


def load_font(name: str, size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(str(FONTS_DIR / name), size)


# ---------------------------------------------------------------------------
# Fast Deterministic Painterly (numpy + PIL) Texture & Lighting Helpers
# Applied ONLY to scene/map artwork BEFORE scrims, pills, and typography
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
    warm_strength: float = 10.0,
    brush_strength: float = 9.0,
    vignette: float = 0.14,
) -> Image.Image:
    """Give a clean procedural render organic gouache brushwork and soft studio lighting."""
    arr = np.asarray(img.convert("RGB"), dtype=np.float32)
    h, w, _ = arr.shape
    n1 = fbm_noise(h, w, seed, octaves=(5, 11, 22))
    n2 = fbm_noise(h, w, seed + 17, octaves=(14, 28, 44))

    # Directional horizontal-ish paint grain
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
    mask = np.clip((noise - 0.44) * 2.2, 0.0, 1.0) * envelope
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
    alpha: int = 58,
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
    """Paint sparkling reflected horizon shimmer on ocean swells."""
    w, h = img.size
    noise = fbm_noise(h, w, seed, octaves=(10, 24, 48))
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    yf = yy / max(1.0, float(h))
    xf = xx / max(1.0, float(w))
    in_water = (yf >= y_start_f) & (yf <= y_end_f)
    dist_x = np.abs(xf - x_center_f)
    cone_w = 0.08 + (yf - y_start_f) * 0.45
    hor_fall = np.clip(1.0 - dist_x / cone_w, 0.0, 1.0)
    stripes = (np.sin(yy * 0.55 + noise * 6.0) * 0.5 + 0.5) * np.clip((noise - 0.35) * 1.8, 0.0, 1.0)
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
    pad_x: int = 7,
    pad_y: int = 2,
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
# 10 Painterly 3x-Supersampled Full-Bleed Editorial Scenes (#3 - #12)
# ---------------------------------------------------------------------------

def render_beijing_full(w: int, h: int) -> Image.Image:
    S = 3
    W3, H3 = w * S, h * S
    im = draw_vertical_gradient(W3, H3, (56, 16, 24, 255), (126, 30, 26, 255))
    add_glow(im, (int(W3 * 0.22), int(H3 * 0.12), int(W3 * 0.78), int(H3 * 0.68)), (242, 164, 68, 120), radius=34)
    d = ImageDraw.Draw(im, "RGBA")

    # Great Hall crimson eaves & shaded gold cornice
    d.polygon([(0, 0), (W3, 0), (W3, int(H3 * 0.16)), (0, int(H3 * 0.16))], fill=(82, 14, 20))
    d.rectangle((0, int(H3 * 0.15), W3, int(H3 * 0.20)), fill=(222, 178, 86))
    d.rectangle((0, int(H3 * 0.17), W3, int(H3 * 0.18)), fill=(246, 214, 128, 160))
    d.rectangle((0, int(H3 * 0.20), W3, int(H3 * 0.22)), fill=(26, 12, 16))

    # Fluted crimson columns with cylindrical side highlights
    for px_f in [0.05, 0.19, 0.75, 0.89]:
        px, pw = int(W3 * px_f), int(W3 * 0.062)
        d.rectangle((px, int(H3 * 0.22), px + pw, H3), fill=(144, 22, 26), outline=(40, 10, 14), width=3)
        d.rectangle((px + 5, int(H3 * 0.22), px + int(pw * 0.36), H3), fill=(212, 74, 58, 145))
        d.rectangle((px + int(pw * 0.72), int(H3 * 0.22), px + pw - 2, H3), fill=(76, 10, 14, 160))

    # Rich crimson drapery with shaded velvet pleats
    d.rectangle((int(W3 * 0.27), int(H3 * 0.22), int(W3 * 0.73), H3), fill=(110, 15, 22))
    for dx_f in range(28, 73, 5):
        dx = int(W3 * (dx_f / 100.0))
        d.rectangle((dx, int(H3 * 0.22), dx + 9, int(H3 * 0.80)), fill=(78, 10, 16, 120))
        d.line([(dx + 11, int(H3 * 0.22)), (dx + 11, int(H3 * 0.80))], fill=(168, 34, 36, 95), width=3)

    # Volumetric light shafts across the summit dais
    add_sun_shafts(im, (0.28, 0.08), (0.52, 0.72), tint=(255, 214, 132), alpha=48, spread=0.22)
    add_sun_shafts(im, (0.72, 0.08), (0.48, 0.72), tint=(255, 214, 132), alpha=44, spread=0.22)

    cx, cy = W3 // 2, int(H3 * 0.34)
    add_glow(im, (cx - 82, cy - 82, cx + 82, cy + 82), (255, 216, 112, 110), radius=24)
    d = ImageDraw.Draw(im, "RGBA")
    d.ellipse((cx - 48, cy - 48, cx + 48, cy + 48), fill=(228, 184, 88), outline=(54, 18, 16), width=4)
    d.ellipse((cx - 34, cy - 34, cx + 34, cy + 34), fill=(156, 24, 28), outline=(248, 214, 122), width=3)

    # Ceremonial flags
    for fx in [int(W3 * 0.33), int(W3 * 0.67)]:
        d.line([(fx, int(H3 * 0.23)), (fx, int(H3 * 0.80))], fill=(228, 188, 94), width=5)
        d.polygon([(fx, int(H3 * 0.24)), (fx - 10, int(H3 * 0.27)), (fx + 10, int(H3 * 0.27))], fill=(246, 208, 108))
        side = -1 if fx < cx else 1
        d.polygon(
            [(fx, int(H3 * 0.29)), (fx + side * 64, int(H3 * 0.34)), (fx + side * 44, int(H3 * 0.62)), (fx, int(H3 * 0.60))],
            fill=(206, 32, 38),
            outline=(46, 12, 14),
            width=3,
        )

    # Warm glowing palace lanterns
    for lx in [int(W3 * 0.14), int(W3 * 0.86)]:
        add_glow(im, (lx - 48, int(H3 * 0.23), lx + 48, int(H3 * 0.50)), (255, 204, 96, 130), radius=20)
        d = ImageDraw.Draw(im, "RGBA")
        d.line([(lx, int(H3 * 0.20)), (lx, int(H3 * 0.29))], fill=(228, 190, 102), width=4)
        d.ellipse((lx - 22, int(H3 * 0.29), lx + 22, int(H3 * 0.44)), fill=(244, 88, 48), outline=(44, 12, 12), width=3)
        d.ellipse((lx - 11, int(H3 * 0.32), lx + 11, int(H3 * 0.41)), fill=(255, 232, 132, 220))

    # Carpeted dais + rim-lit silhouettes in middle band
    d.rectangle((int(W3 * 0.28), int(H3 * 0.66), int(W3 * 0.72), int(H3 * 0.74)), fill=(168, 22, 26))
    for sx, dir_s in [(int(W3 * 0.42), 1), (int(W3 * 0.58), -1)]:
        d.ellipse((sx - 21, int(H3 * 0.40), sx + 21, int(H3 * 0.52)), fill=(22, 22, 28), outline=(242, 204, 126, 155), width=3)
        d.polygon([(sx - 38, int(H3 * 0.69)), (sx - 28, int(H3 * 0.52)), (sx + 28, int(H3 * 0.52)), (sx + 38, int(H3 * 0.69))], fill=(22, 22, 28))
        d.line([(sx + dir_s * 12, int(H3 * 0.56)), (cx, int(H3 * 0.59))], fill=(22, 22, 28), width=12)

    out = im.convert("RGB").resize((w, h), Image.Resampling.LANCZOS)
    return apply_gouache_finish(out, seed=303, warm_strength=8.0, brush_strength=7.0, vignette=0.14)


def render_mauritania_full(w: int, h: int) -> Image.Image:
    S = 3
    W3, H3 = w * S, h * S
    im = draw_vertical_gradient(W3, H3, (36, 62, 108, 255), (234, 148, 78, 255))
    add_glow(im, (int(W3 * 0.16), int(H3 * 0.10), int(W3 * 0.54), int(H3 * 0.50)), (255, 224, 138, 210), radius=28)
    add_cloud_layer(im, 0.06, 0.36, seed=401, tint=(255, 214, 158), alpha_max=72)
    d = ImageDraw.Draw(im, "RGBA")

    # Saharan dunes on right horizon
    d.polygon(
        [(int(W3 * 0.54), int(H3 * 0.42)), (int(W3 * 0.76), int(H3 * 0.33)), (W3, int(H3 * 0.37)), (W3, int(H3 * 0.46)), (int(W3 * 0.50), int(H3 * 0.46))],
        fill=(228, 192, 140),
        outline=(92, 68, 44),
        width=3,
    )
    d.polygon(
        [(int(W3 * 0.76), int(H3 * 0.33)), (W3, int(H3 * 0.37)), (W3, int(H3 * 0.42)), (int(W3 * 0.68), int(H3 * 0.42))],
        fill=(188, 148, 102, 140),
    )

    # Rescue patrol vessel + vivid searchlight
    bx, by = int(W3 * 0.15), int(H3 * 0.40)
    d.polygon([(bx - 46, by + 10), (bx + 46, by + 10), (bx + 56, by - 5), (bx - 32, by - 5)], fill=(22, 32, 48), outline=(12, 16, 24), width=3)
    d.rectangle((bx - 16, by - 22, bx + 18, by - 5), fill=(244, 246, 250), outline=(22, 32, 48), width=3)
    add_glow(im, (bx, by - 36, int(W3 * 0.78), int(H3 * 0.64)), (255, 244, 172, 95), radius=24)
    d = ImageDraw.Draw(im, "RGBA")
    d.polygon([(bx + 18, by - 14), (int(W3 * 0.78), int(H3 * 0.54)), (int(W3 * 0.44), int(H3 * 0.64))], fill=(255, 246, 184, 118))
    d.ellipse((bx + 10, by - 20, bx + 26, by - 6), fill=(255, 250, 210))

    # Atlantic ocean swells + shimmering reflection + capsized ochre pirogue
    wave_layers = [(0.42, (34, 76, 118), 10, 0.0), (0.52, (26, 58, 94), 12, 1.3), (0.64, (18, 44, 76), 14, 2.5), (0.78, (12, 30, 54), 12, 3.6)]
    for idx, (yf, col, amp, phase) in enumerate(wave_layers):
        pts = [(x, int(H3 * yf + math.sin(x / 62.0 + phase) * amp)) for x in range(0, W3 + 20, 18)]
        d.line(pts, fill=(216, 238, 252, 225), width=5)
        d.polygon(pts + [(W3, H3), (0, H3)], fill=col)
        if idx == 1:
            hx, hy = int(W3 * 0.58), int(H3 * 0.53)
            d.polygon(
                [(hx - 122, hy + 18), (hx - 76, hy - 32), (hx + 22, hy - 42), (hx + 112, hy - 10), (hx + 122, hy + 20)],
                fill=(206, 130, 66),
                outline=(22, 16, 12),
                width=5,
            )
            d.line([(hx - 74, hy - 30), (hx + 22, hy - 40), (hx + 108, hy - 10)], fill=(255, 238, 188), width=6)
            for rx in [-48, -14, 20, 54, 84]:
                d.line([(hx + rx, hy - 26), (hx + rx + 8, hy + 12)], fill=(96, 54, 24), width=4)

    add_water_shimmer(im, 0.43, 0.72, 0.35, seed=404, tint=(255, 226, 152), alpha_max=110)
    out = im.convert("RGB").resize((w, h), Image.Resampling.LANCZOS)
    return apply_gouache_finish(out, seed=405, warm_strength=9.0, brush_strength=8.0, vignette=0.14)


def render_venezuela_full(w: int, h: int) -> Image.Image:
    S = 3
    W3, H3 = w * S, h * S
    im = draw_vertical_gradient(W3, H3, (62, 138, 198, 255), (222, 232, 224, 255))
    add_glow(im, (int(W3 * 0.66), int(H3 * 0.04), int(W3 * 0.94), int(H3 * 0.34)), (255, 244, 192, 185), radius=24)
    add_cloud_layer(im, 0.04, 0.30, seed=501, tint=(255, 250, 238), alpha_max=78)
    d = ImageDraw.Draw(im, "RGBA")

    # Atmospheric Ávila ridges with mist & ridge highlights
    d.polygon(
        [(0, int(H3 * 0.50)), (int(W3 * 0.20), int(H3 * 0.28)), (int(W3 * 0.40), int(H3 * 0.38)), (int(W3 * 0.62), int(H3 * 0.18)), (int(W3 * 0.84), int(H3 * 0.30)), (W3, int(H3 * 0.24)), (W3, int(H3 * 0.60)), (0, int(H3 * 0.60))],
        fill=(44, 88, 68),
        outline=(24, 48, 40),
        width=3,
    )
    d.polygon(
        [(0, int(H3 * 0.54)), (int(W3 * 0.30), int(H3 * 0.40)), (int(W3 * 0.56), int(H3 * 0.44)), (int(W3 * 0.88), int(H3 * 0.34)), (W3, int(H3 * 0.40)), (W3, int(H3 * 0.62)), (0, int(H3 * 0.62))],
        fill=(64, 118, 86),
    )
    add_sun_shafts(im, (0.82, 0.16), (0.35, 0.56), tint=(255, 242, 194), alpha=45, spread=0.34)
    d = ImageDraw.Draw(im, "RGBA")

    # Aircraft + shaded metallic sheen + boarding stairs
    d.polygon([(0, int(H3 * 0.22)), (int(W3 * 0.28), int(H3 * 0.25)), (int(W3 * 0.34), int(H3 * 0.32)), (int(W3 * 0.30), int(H3 * 0.38)), (0, int(H3 * 0.38))], fill=(246, 242, 234), outline=(34, 44, 58), width=4)
    d.rectangle((0, int(H3 * 0.29), int(W3 * 0.31), int(H3 * 0.32)), fill=(26, 72, 136))
    for s in range(6):
        sx, sy = int(W3 * 0.26) + s * 18, int(H3 * 0.37) + s * 13
        d.rectangle((sx, sy, sx + 32, sy + 10), fill=(204, 202, 194), outline=(34, 40, 48), width=2)
    d.line([(int(W3 * 0.27), int(H3 * 0.31)), (int(W3 * 0.44), int(H3 * 0.54))], fill=(48, 56, 68), width=4)

    px, py = int(W3 * 0.30), int(H3 * 0.30)
    d.ellipse((px - 12, py - 20, px + 12, py + 2), fill=(214, 174, 146), outline=(24, 24, 30), width=3)
    d.arc((px - 12, py - 22, px + 12, py - 4), 180, 360, fill=(238, 238, 242), width=6)
    d.polygon([(px - 18, py + 42), (px - 14, py + 4), (px + 14, py + 4), (px + 18, py + 42)], fill=(22, 32, 48))
    d.line([(px + 12, py + 9), (px + 30, py - 12)], fill=(22, 32, 48), width=8)

    d.rectangle((0, int(H3 * 0.60), W3, H3), fill=(42, 46, 54))
    for fx_f, fy_f, fw_f in [(0.52, 0.34, 0.14), (0.68, 0.27, 0.16), (0.83, 0.33, 0.14)]:
        fx, fy, fw, fh = int(W3 * fx_f), int(H3 * fy_f), int(W3 * fw_f), int(H3 * 0.18)
        d.line([(fx, fy), (fx, int(H3 * 0.72))], fill=(30, 30, 36), width=4)
        d.rectangle((fx, fy, fx + fw, fy + fh // 3), fill=(244, 200, 44))
        d.rectangle((fx, fy + fh // 3, fx + fw, fy + 2 * fh // 3), fill=(24, 66, 162))
        d.rectangle((fx, fy + 2 * fh // 3, fx + fw, fy + fh), fill=(208, 36, 44))
        d.rectangle((fx, fy, fx + fw, fy + fh), outline=(28, 28, 34), width=2)
    for cx_i in range(int(W3 * 0.38), W3, 34):
        ch = 54 + ((cx_i * 17) % 24)
        by_c = int(H3 * 0.69)
        d.ellipse((cx_i - 10, by_c - ch - 18, cx_i + 10, by_c - ch + 2), fill=(22, 26, 34))
        d.polygon([(cx_i - 17, by_c), (cx_i - 11, by_c - ch), (cx_i + 11, by_c - ch), (cx_i + 17, by_c)], fill=(22, 26, 34))

    out = im.convert("RGB").resize((w, h), Image.Resampling.LANCZOS)
    return apply_gouache_finish(out, seed=505, warm_strength=8.0, brush_strength=7.0, vignette=0.12)


def render_nvidia_full(w: int, h: int) -> Image.Image:
    S = 3
    W3, H3 = w * S, h * S
    im = draw_vertical_gradient(W3, H3, (18, 30, 46, 255), (34, 58, 64, 255))
    add_glow(im, (int(W3 * 0.24), int(H3 * 0.10), int(W3 * 0.76), int(H3 * 0.60)), (68, 232, 148, 130), radius=30)
    add_sun_shafts(im, (0.50, 0.02), (0.50, 0.66), tint=(178, 246, 206), alpha=42, spread=0.30)
    d = ImageDraw.Draw(im, "RGBA")

    trace_col = (84, 232, 152, 145)
    for ty in [0.14, 0.27, 0.40, 0.53]:
        y = int(H3 * ty)
        d.line([(0, y), (int(W3 * 0.32), y), (int(W3 * 0.38), y - 16)], fill=trace_col, width=4)
        d.line([(W3, y), (int(W3 * 0.68), y), (int(W3 * 0.62), y - 16)], fill=trace_col, width=4)

    # Fluted Senate marble columns
    for cx_f in [0.10, 0.24, 0.76, 0.90]:
        cx = int(W3 * cx_f)
        d.rectangle((cx - 22, 0, cx + 22, int(H3 * 0.62)), fill=(226, 216, 194, 92), outline=(242, 232, 210, 128), width=2)
        d.rectangle((cx - 10, 0, cx + 2, int(H3 * 0.62)), fill=(246, 238, 222, 55))

    dx, dy, ds = int(W3 * 0.50), int(H3 * 0.32), int(H3 * 0.20)
    d.rounded_rectangle((dx - ds, dy - ds, dx + ds, dy + ds), radius=14, fill=(14, 72, 50, 238), outline=(108, 242, 166), width=5)
    d.rounded_rectangle((dx - ds + 22, dy - ds + 22, dx + ds - 22, dy + ds - 22), radius=8, fill=(28, 120, 82), outline=(168, 250, 202), width=3)
    for off in range(-ds + 24, ds - 16, 24):
        d.line([(dx + off, dy - ds - 12), (dx + off, dy - ds)], fill=(230, 192, 104), width=4)
        d.line([(dx - ds - 12, dy + off), (dx - ds, dy + off)], fill=(230, 192, 104), width=4)
        d.line([(dx + ds, dy + off), (dx + ds + 12, dy + off)], fill=(230, 192, 104), width=4)

    wx, wy = W3 // 2, int(H3 * 0.44)
    d.ellipse((wx - 26, wy - 56, wx + 26, wy - 4), fill=(22, 24, 30), outline=(238, 230, 210, 175), width=3)
    d.polygon([(wx - 74, int(H3 * 0.68)), (wx - 46, wy), (wx + 46, wy), (wx + 74, int(H3 * 0.68))], fill=(18, 20, 26), outline=(84, 90, 102), width=3)
    d.polygon([(wx - 14, wy), (wx, wy + 38), (wx + 14, wy)], fill=(54, 58, 68))

    d.rectangle((0, int(H3 * 0.62), W3, H3), fill=(82, 38, 22), outline=(26, 12, 8), width=4)
    d.rectangle((0, int(H3 * 0.62), W3, int(H3 * 0.65)), fill=(142, 78, 46))
    for mx, lean in [(wx - 58, 22), (wx + 58, -22)]:
        d.rectangle((mx - 11, int(H3 * 0.60), mx + 11, int(H3 * 0.65)), fill=(28, 30, 36))
        d.line([(mx, int(H3 * 0.60)), (mx + lean, int(H3 * 0.48))], fill=(218, 200, 148), width=5)
        d.ellipse((mx + lean - 8, int(H3 * 0.46), mx + lean + 8, int(H3 * 0.50)), fill=(30, 32, 38), outline=(232, 212, 152), width=2)

    out = im.convert("RGB").resize((w, h), Image.Resampling.LANCZOS)
    return apply_gouache_finish(out, seed=606, warm_strength=7.0, brush_strength=7.0, vignette=0.14)


def render_nepal_full(w: int, h: int) -> Image.Image:
    S = 3
    W3, H3 = w * S, h * S
    im = draw_vertical_gradient(W3, H3, (22, 36, 74, 255), (112, 134, 174, 255))
    add_glow(im, (int(W3 * 0.34), int(H3 * 0.04), int(W3 * 0.88), int(H3 * 0.36)), (248, 186, 126, 95), radius=28)
    add_cloud_layer(im, 0.32, 0.54, seed=701, tint=(214, 224, 242), alpha_max=72)
    d = ImageDraw.Draw(im, "RGBA")

    ridges = [
        [(0, int(H3 * 0.50)), (int(W3 * 0.14), int(H3 * 0.18)), (int(W3 * 0.22), int(H3 * 0.26)), (int(W3 * 0.34), int(H3 * 0.10)), (int(W3 * 0.48), int(H3 * 0.44))],
        [(int(W3 * 0.30), int(H3 * 0.48)), (int(W3 * 0.52), int(H3 * 0.06)), (int(W3 * 0.66), int(H3 * 0.26)), (int(W3 * 0.78), int(H3 * 0.46))],
        [(int(W3 * 0.60), int(H3 * 0.48)), (int(W3 * 0.82), int(H3 * 0.12)), (int(W3 * 0.91), int(H3 * 0.22)), (W3, int(H3 * 0.16)), (W3, int(H3 * 0.50))],
    ]
    for r in ridges:
        d.polygon(r, fill=(76, 98, 136), outline=(22, 28, 46), width=3)
    snow_polys = [
        [(int(W3 * 0.14), int(H3 * 0.18)), (int(W3 * 0.08), int(H3 * 0.30)), (int(W3 * 0.16), int(H3 * 0.27)), (int(W3 * 0.22), int(H3 * 0.26))],
        [(int(W3 * 0.34), int(H3 * 0.10)), (int(W3 * 0.27), int(H3 * 0.26)), (int(W3 * 0.35), int(H3 * 0.23)), (int(W3 * 0.40), int(H3 * 0.26))],
        [(int(W3 * 0.52), int(H3 * 0.06)), (int(W3 * 0.42), int(H3 * 0.25)), (int(W3 * 0.53), int(H3 * 0.21)), (int(W3 * 0.60), int(H3 * 0.24))],
        [(int(W3 * 0.82), int(H3 * 0.12)), (int(W3 * 0.73), int(H3 * 0.27)), (int(W3 * 0.83), int(H3 * 0.23)), (int(W3 * 0.90), int(H3 * 0.26))],
    ]
    for sp in snow_polys:
        d.polygon(sp, fill=(246, 244, 248))

    d.polygon([(0, int(H3 * 0.38)), (int(W3 * 0.38), int(H3 * 0.52)), (0, int(H3 * 0.68))], fill=(40, 52, 48))
    d.polygon([(W3, int(H3 * 0.36)), (int(W3 * 0.62), int(H3 * 0.52)), (W3, int(H3 * 0.68))], fill=(32, 44, 42))
    d.polygon([(int(W3 * 0.36), int(H3 * 0.48)), (int(W3 * 0.64), int(H3 * 0.48)), (int(W3 * 0.82), int(H3 * 0.80)), (int(W3 * 0.18), int(H3 * 0.80))], fill=(124, 98, 78))

    flag_cols = [(36, 98, 186), (242, 240, 232), (204, 46, 46), (38, 138, 76), (238, 186, 46)]
    rope_pts = [(int(W3 * (0.06 + (i / 12.0) * 0.88)), int(H3 * (0.28 + math.sin((i / 12.0) * math.pi) * 0.09))) for i in range(13)]
    d.line(rope_pts, fill=(26, 26, 32), width=3)
    for i in range(10):
        t = (i + 0.5) / 10.5
        fx, fy = int(W3 * (0.10 + t * 0.80)), int(H3 * (0.28 + math.sin(t * math.pi) * 0.09))
        d.polygon([(fx, fy), (fx + 32, fy + 2), (fx + 28, fy + 28), (fx - 3, fy + 26)], fill=flag_cols[i % 5], outline=(28, 28, 34), width=2)

    # Butter lamps row positioned cleanly above bottom scrim
    d.polygon([(0, int(H3 * 0.50)), (W3, int(H3 * 0.50)), (W3, H3), (0, H3)], fill=(18, 20, 26))
    for cx_f in [0.16, 0.27, 0.38, 0.50, 0.62, 0.73, 0.84]:
        cx, cy = int(W3 * cx_f), int(H3 * 0.53)
        add_glow(im, (cx - 34, cy - 34, cx + 34, cy + 16), (255, 208, 88, 180), radius=15)
        d = ImageDraw.Draw(im, "RGBA")
        d.polygon([(cx - 11, cy + 2), (cx + 11, cy + 2), (cx + 7, cy + 11), (cx - 7, cy + 11)], fill=(218, 170, 80), outline=(40, 26, 12), width=2)
        d.polygon([(cx, cy - 17), (cx + 6, cy - 2), (cx, cy + 2), (cx - 6, cy - 2)], fill=(255, 240, 152))

    out = im.convert("RGB").resize((w, h), Image.Resampling.LANCZOS)
    return apply_gouache_finish(out, seed=707, warm_strength=8.0, brush_strength=7.0, vignette=0.14)


def render_riyadh_full(w: int, h: int) -> Image.Image:
    S = 3
    W3, H3 = w * S, h * S
    im = draw_vertical_gradient(W3, H3, (14, 24, 52, 255), (84, 56, 88, 255))
    add_glow(im, (int(W3 * 0.54), int(H3 * 0.12), int(W3 * 0.84), int(H3 * 0.44)), (248, 110, 50, 165), radius=26)
    add_cloud_layer(im, 0.08, 0.38, seed=801, tint=(182, 148, 168), alpha_max=48)
    d = ImageDraw.Draw(im, "RGBA")

    d.rectangle((0, int(H3 * 0.52), W3, H3), fill=(44, 34, 56))
    for tx_f, ty_f, tw_f in [(0.08, 0.42, 0.09), (0.21, 0.34, 0.10), (0.64, 0.30, 0.11), (0.78, 0.38, 0.10), (0.89, 0.44, 0.08)]:
        tx, ty, tw = int(W3 * tx_f), int(H3 * ty_f), int(W3 * tw_f)
        d.rectangle((tx, ty, tx + tw, H3), fill=(26, 30, 50), outline=(14, 16, 28), width=3)
        for wy in range(ty + 14, int(H3 * 0.70), 16):
            d.line([(tx + 8, wy), (tx + tw - 8, wy)], fill=(156, 184, 226, 110), width=3)

    sx, sy = int(W3 * 0.69), int(H3 * 0.34)
    for k, rad in enumerate([16, 22, 28, 34]):
        d.ellipse((sx + k * 20 - rad, sy - k * 12 - rad, sx + k * 20 + rad, sy - k * 12 + rad), fill=(138, 138, 152, 175 - k * 25))
    d.ellipse((sx - 11, sy - 9, sx + 11, sy + 13), fill=(248, 138, 52, 235))

    kx, kw, ky = int(W3 * 0.44), int(W3 * 0.16), int(H3 * 0.11)
    d.polygon([(kx - kw // 2, H3), (kx - int(kw * 0.36), ky), (kx + int(kw * 0.36), ky), (kx + kw // 2, H3)], fill=(50, 66, 98), outline=(16, 20, 34), width=3)
    cut_pts = [(int(kx + (-1.0 + 2.0 * (i / 20.0)) * (kw * 0.25)), int(ky + 84 - (1.0 - (-1.0 + 2.0 * (i / 20.0)) ** 2) * 72)) for i in range(21)]
    cut_pts.extend([(int(kx + kw * 0.25), ky + 12), (int(kx - kw * 0.25), ky + 12)])
    d.polygon(cut_pts, fill=(24, 28, 56))
    d.rectangle((int(kx - kw * 0.34), ky + 6, int(kx + kw * 0.34), ky + 15), fill=(216, 228, 250), outline=(22, 26, 44), width=2)

    pts = [(int(W3 * (0.14 + (i / 24.0) * 0.56)), int(H3 * (0.60 - math.sin((i / 24.0) * math.pi * 0.78) * 0.48))) for i in range(25)]
    d.line(pts, fill=(255, 228, 138, 245), width=7)
    d.line(pts, fill=(255, 255, 245), width=3)
    ix, iy = pts[-1]
    d.ellipse((ix - 32, iy - 32, ix + 32, iy + 32), fill=(248, 96, 48, 155))
    d.ellipse((ix - 15, iy - 15, ix + 15, iy + 15), fill=(255, 240, 160))

    out = im.convert("RGB").resize((w, h), Image.Resampling.LANCZOS)
    return apply_gouache_finish(out, seed=808, warm_strength=7.0, brush_strength=7.0, vignette=0.14)


def render_india_full(w: int, h: int) -> Image.Image:
    S = 3
    W3, H3 = w * S, h * S
    im = draw_vertical_gradient(W3, H3, (44, 66, 108, 255), (226, 168, 98, 255))
    add_glow(im, (int(W3 * 0.24), int(H3 * 0.14), int(W3 * 0.76), int(H3 * 0.62)), (255, 208, 120, 135), radius=26)
    add_cloud_layer(im, 0.05, 0.34, seed=901, tint=(255, 226, 178), alpha_max=68)
    d = ImageDraw.Draw(im, "RGBA")

    d.rectangle((0, int(H3 * 0.44), W3, int(H3 * 0.50)), fill=(240, 140, 58, 145))
    d.rectangle((0, int(H3 * 0.50), W3, int(H3 * 0.56)), fill=(246, 242, 232, 145))
    d.rectangle((0, int(H3 * 0.56), W3, H3), fill=(32, 124, 70, 165))

    cx, base_y = W3 // 2, int(H3 * 0.61)
    d.ellipse((cx - int(W3 * 0.24), int(H3 * 0.15), cx + int(W3 * 0.24), int(H3 * 0.41)), fill=(176, 124, 90), outline=(48, 28, 18), width=3)
    d.rectangle((int(W3 * 0.14), int(H3 * 0.28), int(W3 * 0.86), base_y), fill=(222, 182, 142), outline=(48, 28, 18), width=3)
    d.rectangle((int(W3 * 0.12), int(H3 * 0.25), int(W3 * 0.88), int(H3 * 0.30)), fill=(192, 132, 92), outline=(48, 28, 18), width=3)
    for i in range(9):
        px = int(W3 * (0.18 + i * 0.08))
        d.rectangle((px - 8, int(H3 * 0.31), px + 8, base_y - 6), fill=(242, 216, 184), outline=(58, 34, 22), width=2)
    for r_f, col in [(0.16, (255, 224, 136, 235)), (0.12, (255, 200, 96, 235)), (0.08, (184, 29, 36, 235))]:
        rr = int(W3 * r_f)
        d.arc((cx - rr, base_y - rr, cx + rr, base_y + rr), 185, 355, fill=col, width=7)
    d.rectangle((0, base_y, W3, H3), fill=(26, 20, 18))

    out = im.convert("RGB").resize((w, h), Image.Resampling.LANCZOS)
    return apply_gouache_finish(out, seed=909, warm_strength=8.0, brush_strength=7.0, vignette=0.14)


def render_france_haiti_full(w: int, h: int) -> Image.Image:
    S = 3
    W3, H3 = w * S, h * S
    im = draw_vertical_gradient(W3, H3, (26, 42, 76, 255), (148, 118, 110, 255))
    add_glow(im, (int(W3 * 0.56), int(H3 * 0.14), int(W3 * 0.90), int(H3 * 0.56)), (240, 196, 102, 125), radius=24)
    add_sun_shafts(im, (0.74, 0.10), (0.34, 0.54), tint=(255, 226, 168), alpha=42, spread=0.28)
    d = ImageDraw.Draw(im, "RGBA")

    d.polygon([(int(W3 * 0.06), int(H3 * 0.24)), (int(W3 * 0.28), int(H3 * 0.12)), (int(W3 * 0.50), int(H3 * 0.24))], fill=(220, 210, 192), outline=(34, 38, 48), width=3)
    d.rectangle((int(W3 * 0.08), int(H3 * 0.24), int(W3 * 0.48), int(H3 * 0.54)), fill=(202, 192, 174), outline=(34, 38, 48), width=3)
    for cx_f in [0.13, 0.21, 0.29, 0.37, 0.44]:
        cx = int(W3 * cx_f)
        d.rectangle((cx - 8, int(H3 * 0.26), cx + 8, int(H3 * 0.52)), fill=(238, 230, 214), outline=(42, 46, 56), width=2)

    d.rectangle((0, int(H3 * 0.51), W3, H3), fill=(18, 38, 66))
    sx = int(W3 * 0.74)
    d.line([(sx, int(H3 * 0.12)), (sx, int(H3 * 0.48))], fill=(228, 190, 102), width=6)
    d.line([(sx - 76, int(H3 * 0.20)), (sx + 76, int(H3 * 0.20))], fill=(228, 190, 102), width=5)
    for pan_x in [sx - 70, sx + 70]:
        d.line([(pan_x, int(H3 * 0.20)), (pan_x - 22, int(H3 * 0.36))], fill=(228, 190, 102), width=3)
        d.line([(pan_x, int(H3 * 0.20)), (pan_x + 22, int(H3 * 0.36))], fill=(228, 190, 102), width=3)
        d.pieslice((pan_x - 26, int(H3 * 0.33), pan_x + 26, int(H3 * 0.43)), 0, 180, fill=(222, 178, 84), outline=(48, 32, 16), width=2)
    d.rounded_rectangle((int(W3 * 0.54), int(H3 * 0.44), int(W3 * 0.92), int(H3 * 0.55)), radius=8, fill=(242, 228, 194), outline=(68, 44, 24), width=3)

    out = im.convert("RGB").resize((w, h), Image.Resampling.LANCZOS)
    return apply_gouache_finish(out, seed=1010, warm_strength=8.0, brush_strength=7.0, vignette=0.14)


def render_korea_full(w: int, h: int) -> Image.Image:
    S = 3
    W3, H3 = w * S, h * S
    im = draw_vertical_gradient(W3, H3, (18, 36, 64, 255), (86, 112, 144, 255))
    add_glow(im, (W3 // 2 - 92, int(H3 * 0.16), W3 // 2 + 92, int(H3 * 0.54)), (232, 190, 102, 105), radius=24)
    add_cloud_layer(im, 0.04, 0.26, seed=1101, tint=(182, 200, 224), alpha_max=45)
    d = ImageDraw.Draw(im, "RGBA")

    d.polygon([(int(W3 * 0.24), int(H3 * 0.15)), (W3 // 2, int(H3 * 0.05)), (int(W3 * 0.76), int(H3 * 0.15))], fill=(188, 186, 178), outline=(28, 34, 46), width=3)
    d.ellipse((W3 // 2 - 16, int(H3 * 0.08), W3 // 2 + 16, int(H3 * 0.14)), fill=(220, 180, 92), outline=(48, 32, 12), width=2)
    d.rectangle((int(W3 * 0.12), int(H3 * 0.19), int(W3 * 0.88), int(H3 * 0.56)), fill=(200, 198, 190), outline=(28, 34, 46), width=3)
    d.rectangle((int(W3 * 0.10), int(H3 * 0.15), int(W3 * 0.90), int(H3 * 0.20)), fill=(162, 162, 156), outline=(28, 34, 46), width=3)
    for cx_f in [0.18, 0.30, 0.42, 0.58, 0.70, 0.82]:
        cx = int(W3 * cx_f)
        d.rectangle((cx - 9, int(H3 * 0.20), cx + 9, int(H3 * 0.54)), fill=(228, 224, 214), outline=(42, 48, 60), width=2)
        d.rectangle((cx - 28, int(H3 * 0.24), cx - 18, int(H3 * 0.48)), fill=(242, 214, 146, 125))

    d.rectangle((0, int(H3 * 0.52), W3, H3), fill=(32, 22, 18))
    gx, gy = int(W3 * 0.50), int(H3 * 0.40)
    d.ellipse((gx - 52, int(H3 * 0.49), gx + 52, int(H3 * 0.57)), fill=(146, 86, 46), outline=(24, 14, 8), width=3)
    d.line([(gx + 12, gy), (gx + 98, gy + 40)], fill=(160, 96, 50), width=14)
    d.rounded_rectangle((gx - 40, gy - 19, gx + 40, gy + 19), radius=8, fill=(136, 76, 38), outline=(24, 14, 8), width=4)
    d.rectangle((gx - 15, gy - 19, gx + 15, gy + 19), fill=(220, 180, 92), outline=(48, 32, 12), width=2)

    out = im.convert("RGB").resize((w, h), Image.Resampling.LANCZOS)
    return apply_gouache_finish(out, seed=1111, warm_strength=8.0, brush_strength=7.0, vignette=0.14)


def render_hormuz_gaza_full(w: int, h: int) -> Image.Image:
    S = 3
    W3, H3 = w * S, h * S
    im = draw_vertical_gradient(W3, H3, (16, 26, 52, 255), (118, 68, 58, 255))
    add_glow(im, (int(W3 * 0.36), int(H3 * 0.22), int(W3 * 0.64), int(H3 * 0.58)), (250, 102, 40, 185), radius=26)
    add_cloud_layer(im, 0.08, 0.36, seed=1201, tint=(210, 152, 134), alpha_max=55)
    d = ImageDraw.Draw(im, "RGBA")

    d.polygon([(0, int(H3 * 0.44)), (int(W3 * 0.36), int(H3 * 0.36)), (int(W3 * 0.70), int(H3 * 0.40)), (W3, int(H3 * 0.37)), (W3, int(H3 * 0.48)), (0, int(H3 * 0.48))], fill=(148, 118, 86))
    d.rectangle((int(W3 * 0.14), int(H3 * 0.28), int(W3 * 0.18), int(H3 * 0.44)), fill=(38, 46, 62))
    d.ellipse((int(W3 * 0.13), int(H3 * 0.26), int(W3 * 0.19), int(H3 * 0.31)), fill=(128, 206, 248, 230))

    d.rectangle((0, int(H3 * 0.46), W3, H3), fill=(14, 34, 58))
    for wf, col in [(0.56, (10, 26, 46)), (0.70, (8, 18, 36))]:
        pts = [(x, int(H3 * wf + math.sin(x / 46.0) * 8)) for x in range(0, W3 + 20, 18)] + [(W3, H3), (0, H3)]
        d.polygon(pts, fill=col)

    tx, ty = int(W3 * 0.56), int(H3 * 0.52)
    d.polygon([(tx - 144, ty), (tx + 136, ty), (tx + 164, ty - 28), (tx - 130, ty - 28)], fill=(26, 30, 42), outline=(12, 14, 20), width=3)
    d.rectangle((tx + 64, ty - 60, tx + 112, ty - 28), fill=(218, 214, 204), outline=(20, 24, 32), width=3)
    for k, rad in enumerate([22, 32, 42, 52]):
        d.ellipse((tx - 24 - k * 26 - rad, ty - 42 - k * 20 - rad, tx - 24 - k * 26 + rad, ty - 42 - k * 20 + rad), fill=(36, 36, 44, 210 - k * 35))
    d.ellipse((tx - 56, ty - 64, tx + 14, ty - 12), fill=(242, 86, 34, 235))
    d.ellipse((tx - 36, ty - 50, tx - 2, ty - 20), fill=(255, 214, 96))

    add_water_shimmer(im, 0.50, 0.72, 0.52, seed=1204, tint=(255, 168, 86), alpha_max=115)
    out = im.convert("RGB").resize((w, h), Image.Resampling.LANCZOS)
    return apply_gouache_finish(out, seed=1212, warm_strength=8.0, brush_strength=7.0, vignette=0.14)


# ---------------------------------------------------------------------------
# Editorial World Dispatch Map (Pins 1-12 + Brief Diamonds)
# ---------------------------------------------------------------------------

def lonlat_to_xy(lon: float, lat: float, w: int, h: int) -> tuple[int, int]:
    x = int(round((lon + 180.0) / 360.0 * w))
    y = int(round((86.0 - lat) / 148.0 * h))
    return x, y


def render_world_map(w: int, h: int) -> Image.Image:
    S = 3
    W3, H3 = w * S, h * S
    im = draw_vertical_gradient(W3, H3, (18, 48, 80, 255), (12, 32, 56, 255))
    d = ImageDraw.Draw(im, "RGBA")

    grid_col = (50, 88, 128, 155)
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

    # Soft coastal bathymetry halo around continents
    coast_layer = Image.new("RGBA", (W3, H3), (0, 0, 0, 0))
    cd = ImageDraw.Draw(coast_layer, "RGBA")
    for poly in continents:
        pts = [lonlat_to_xy(lon, lat, W3, H3) for lon, lat in poly]
        cd.polygon(pts, fill=(84, 152, 206, 95))
    coast_layer = coast_layer.filter(ImageFilter.GaussianBlur(radius=14))
    im.alpha_composite(coast_layer)
    d = ImageDraw.Draw(im, "RGBA")

    land_fill = (240, 228, 200)
    land_edge = (18, 28, 44)
    for poly in continents:
        pts = [lonlat_to_xy(lon, lat, W3, H3) for lon, lat in poly]
        d.polygon(pts, fill=land_fill, outline=land_edge, width=3)

    # Equatorial Pacific El Niño band (#2)
    ex_l, ey_l = lonlat_to_xy(-165, 0, W3, H3)
    ex_r, ey_r = lonlat_to_xy(-95, 0, W3, H3)
    d.rounded_rectangle((ex_l, ey_l - 12, ex_r, ey_r + 12), radius=10, fill=(228, 74, 42, 160), outline=(255, 212, 134, 220), width=2)

    # Curved Paris-Haiti arc & brief diamonds
    px_p, py_p = lonlat_to_xy(3.5, 47.0, W3, H3)
    hx_h, hy_h = lonlat_to_xy(-72.3, 18.5, W3, H3)
    d.line([(px_p, py_p), ((px_p + hx_h) // 2 + 12, (py_p + hy_h) // 2 + 16), (hx_h, hy_h)], fill=(238, 198, 114, 220), width=3)
    d.ellipse((hx_h - 10, hy_h - 10, hx_h + 10, hy_h + 10), fill=(238, 198, 114), outline=(20, 24, 32), width=2)

    for b_lon, b_lat in [(10.0, 56.0), (10.0, 62.0), (25.0, 12.0), (24.0, -28.0), (138.0, -25.0), (51.5, 25.3)]:
        bx_m, by_m = lonlat_to_xy(b_lon, b_lat, W3, H3)
        d.polygon([(bx_m, by_m - 11), (bx_m + 11, by_m), (bx_m, by_m + 11), (bx_m - 11, by_m)], fill=(238, 198, 102), outline=(20, 24, 32), width=2)

    pin_font = load_font("segoeuib.ttf", 25)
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
        r = 24
        d.ellipse((px - r - 4, py - r - 4, px + r + 4, py + r + 4), fill=(255, 255, 255))
        d.ellipse((px - r, py - r, px + r, py + r), fill=col, outline=(20, 24, 32), width=2)
        s = str(num)
        tb = d.textbbox((0, 0), s, font=pin_font)
        tw, th = tb[2] - tb[0], tb[3] - tb[1]
        d.text((px - tw // 2 - tb[0], py - th // 2 - tb[1] - 1), s, font=pin_font, fill=(255, 255, 255))

    return im.convert("RGB").resize((w, h), Image.Resampling.LANCZOS)


# ---------------------------------------------------------------------------
# Front Page Composition (V5 — 300px-Proof Crisp Text + Lossless PNG)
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
    draw_pill(d, x + 7, y + 6, pill_txt, pill_col, f_pill, pad_x=7, pad_y=2)

    tx = x + 8
    max_tw = cw - 16
    hb = d.textbbox((0, 0), head, font=f_head)
    db = d.textbbox((0, 0), deck, font=f_deck)
    if (hb[2] - hb[0]) > max_tw:
        raise ValueError(f"Card headline overflow: {head!r} ({hb[2] - hb[0]} > {max_tw})")
    if (db[2] - db[0]) > max_tw:
        raise ValueError(f"Card deck overflow: {deck!r} ({db[2] - db[0]} > {max_tw})")

    draw_text_shadow(d, (tx - hb[0], y + ch - 45 - hb[1]), head, font=f_head, fill=(255, 255, 255))
    draw_text_shadow(d, (tx - db[0], y + ch - 21 - db[1]), deck, font=f_deck, fill=(242, 238, 228))


def build(smooth_heroes: bool = False) -> None:
    canvas = Image.new("RGB", (W, H), BG_IVORY)
    d = ImageDraw.Draw(canvas)

    # Fonts tuned specifically for 300px zero-misread sharpness
    f_mast = load_font("georgiab.ttf", 40)
    f_stamp = load_font("segoeuib.ttf", 14)
    f_date = load_font("segoeuib.ttf", 24)
    f_date_sub = load_font("segoeuib.ttf", 13)

    f_pill = load_font("segoeuib.ttf", 13)
    f_hero_h = load_font("arialbd.ttf", 22)
    f_hero_s = load_font("segoeuib.ttf", 15)
    f_callout = load_font("segoeuib.ttf", 17)

    f_card_h = load_font("arialbd.ttf", 17)
    f_card_s = load_font("segoeuib.ttf", 14)

    f_tick_hdr = load_font("segoeuib.ttf", 14)
    f_tick_lead = load_font("segoeuib.ttf", 14)
    f_tick_body = load_font("segoeuib.ttf", 14)

    # 1. BAND 1: MASTHEAD (y: 0..80)
    d.rectangle((0, 0, W, 48), fill=NAVY_MAST)
    d.line([(0, 2), (W, 2)], fill=GOLD_ACCENT, width=2)
    d.line([(0, 46), (W, 46)], fill=GOLD_ACCENT, width=1)

    title = "WORLD NEWS"
    tb = d.textbbox((0, 0), title, font=f_mast)
    tw, th = tb[2] - tb[0], tb[3] - tb[1]
    d.text(((W - tw) // 2 - tb[0], (48 - th) // 2 - tb[1] - 1), title, font=f_mast, fill=(255, 255, 255))

    d.text((14, 15), "6 CONTINENTS · 12 REGIONS", font=f_stamp, fill=GOLD_ACCENT)
    r_stamp = "28 SOURCED STORIES · 3 DEC"
    rb = d.textbbox((0, 0), r_stamp, font=f_stamp)
    d.text((W - 14 - (rb[2] - rb[0]), 15), r_stamp, font=f_stamp, fill=GOLD_ACCENT)

    d.rectangle((0, 48, W, 80), fill=CRIMSON)
    date_txt = "THURSDAY, 3 DECEMBER 2026"
    db = d.textbbox((0, 0), date_txt, font=f_date)
    dw, dh = db[2] - db[0], db[3] - db[1]
    d.text(((W - dw) // 2 - db[0], 48 + (32 - dh) // 2 - db[1] - 1), date_txt, font=f_date, fill=(255, 255, 255))
    d.text((14, 55), "00:00–23:59 UTC", font=f_date_sub, fill=(255, 255, 255))
    ed_r = "WORLD EDITION"
    erb = d.textbbox((0, 0), ed_r, font=f_date_sub)
    d.text((W - 14 - (erb[2] - erb[0]), 55), ed_r, font=f_date_sub, fill=(255, 255, 255))

    # 2. BAND 2: TWIN AI HERO SCENES (y: 86..308, h=222)
    hero_specs = [
        {
            "x": 10,
            "img": WORK_PANELS / "p1_kyiv.jpg",
            "focus_y": 0.46,
            "pill": ("1 · EUROPE · WAR", CRIMSON),
            "head": "Kyiv Mall Hit in Wave of Strikes",
            "sub": "4 dead, 26 hurt at Oasis mall; 3-day toll 33+ (UN/AP)",
            "callout": None,
        },
        {
            "x": 516,
            "img": WORK_PANELS / "p2_climate.jpg",
            "focus_y": 0.45,
            "pill": ("2 · GLOBAL · CLIMATE", AMBER_TAG),
            "head": "Nov. First Month Past +2°C",
            "sub": "Prelim. Copernicus +2.05°C; WMO warns El Niño",
            "callout": "+2.05°C",
        },
    ]

    hw, hh, hy = 498, 222, 86
    hero_scrim = draw_vertical_gradient(hw, int(hh * 0.47), (10, 14, 22, 0), (10, 14, 22, 248))

    for hs in hero_specs:
        src_im = Image.open(hs["img"]).convert("RGB")
        if smooth_heroes:
            src_im = src_im.filter(ImageFilter.MedianFilter(size=3))
        panel = cover_crop(src_im, hw, hh, focus_y=hs["focus_y"]).convert("RGBA")
        panel.alpha_composite(hero_scrim, (0, hh - hero_scrim.height))
        canvas.paste(panel.convert("RGB"), (hs["x"], hy))
        d.rectangle((hs["x"], hy, hs["x"] + hw - 1, hy + hh - 1), outline=INK_DARK, width=2)
        draw_pill(d, hs["x"] + 9, hy + 8, hs["pill"][0], hs["pill"][1], f_pill)

        if hs["callout"]:
            cb = d.textbbox((0, 0), hs["callout"], font=f_callout)
            cw_t, ch_t = cb[2] - cb[0], cb[3] - cb[1]
            cx, cy = hs["x"] + hw - cw_t - 134, hy + 82
            d.rounded_rectangle((cx - 8, cy - 4, cx + cw_t + 9, cy + ch_t + 7), radius=4, fill=(255, 255, 255), outline=CRIMSON, width=2)
            d.line([(cx + cw_t + 9, cy + ch_t // 2 + 1), (cx + cw_t + 28, cy + ch_t // 2 + 1)], fill=(255, 255, 255), width=2)
            d.text((cx - cb[0], cy - cb[1]), hs["callout"], font=f_callout, fill=CRIMSON)

        tx = hs["x"] + 12
        hb = d.textbbox((0, 0), hs["head"], font=f_hero_h)
        sb = d.textbbox((0, 0), hs["sub"], font=f_hero_s)
        draw_text_shadow(d, (tx - hb[0], hy + hh - 53 - hb[1]), hs["head"], font=f_hero_h, fill=(255, 255, 255))
        draw_text_shadow(d, (tx - sb[0], hy + hh - 24 - sb[1]), hs["sub"], font=f_hero_s, fill=(242, 238, 228))

    # 3. BAND 3: 4 PAINTERLY SCENES (#3-#6) (y: 314..486, h=172)
    cw4 = 245
    xs4 = [10, 263, 516, 769]
    scrim_172 = draw_vertical_gradient(cw4, int(172 * 0.48), (10, 14, 22, 0), (10, 14, 22, 250))
    row3_cards = [
        (render_beijing_full, ("3 · EAST ASIA", CRIMSON), "Kim Wraps Beijing Visit", "Dec 1–3 Xi Jinping talks (AP)"),
        (render_mauritania_full, ("4 · AFRICA", NAVY_TAG), "220+ Dead Off Mauritania", "Senegal–Spain boat sinks (IOM)"),
        (render_venezuela_full, ("5 · AMERICAS", TEAL_TAG), "González Returns Home", "Caracas exile ends (Al Jazeera)"),
        (render_nvidia_full, ("6 · U.S. TECH", EMERALD_TAG), "Nvidia CEO Faces Senate", "China AI chip hearing (AP)"),
    ]
    for idx, (fn, (ptxt, pcol), head, deck) in enumerate(row3_cards):
        art = fn(cw4, 172)
        paste_full_bleed_card(canvas, d, xs4[idx], 314, cw4, 172, art, scrim_172, ptxt, pcol, head, deck, f_pill, f_card_h, f_card_s)

    # 4. BAND 4: WORLD DISPATCH MAP (x: 10..508) + 2 PAINTERLY SCENES (#7-#8) (y: 492..664, h=172)
    mx, my, mw, mh = 10, 492, 498, 172
    map_img = render_world_map(mw - 2, mh - 2)
    canvas.paste(map_img, (mx + 1, my + 1))
    d.rectangle((mx, my, mx + mw - 1, my + mh - 1), outline=INK_DARK, width=1)
    draw_pill(d, mx + 7, my + 6, "WORLD DISPATCH MAP · 3 DEC 2026", NAVY_MAST, f_pill, pad_x=7, pad_y=2)
    d.rectangle((mx + 1, my + mh - 22, mx + mw - 2, my + mh - 2), fill=NAVY_MAST)
    m_foot = "PINS 1–12 LINKED TO SCENES · ALL 6 CONTINENTS"
    mfb = d.textbbox((0, 0), m_foot, font=f_pill)
    d.text((mx + (mw - (mfb[2] - mfb[0])) // 2 - mfb[0], my + mh - 19 - mfb[1]), m_foot, font=f_pill, fill=GOLD_ACCENT)

    row4_cards = [
        (516, render_nepal_full, ("7 · SOUTH ASIA", AMBER_TAG), "Nepal Rules Missing Dead", "Dec 3: 3,915 declared (CNN)"),
        (769, render_riyadh_full, ("8 · MIDEAST", CRIMSON), "Houthi Strikes in Saudi", "Riyadh hit; 4 Syrian dead (Ind.)"),
    ]
    for cx, fn, (ptxt, pcol), head, deck in row4_cards:
        art = fn(cw4, 172)
        paste_full_bleed_card(canvas, d, cx, 492, cw4, 172, art, scrim_172, ptxt, pcol, head, deck, f_pill, f_card_h, f_card_s)

    # 5. BAND 5: 4 PAINTERLY SCENES (#9-#12) (y: 670..842, h=172)
    row5_cards = [
        (render_india_full, ("9 · INDIA", AMBER_TAG), "India Passes 850-Seat Bill", "+33% women's quota (Hindu)"),
        (render_france_haiti_full, ("10 · FRANCE–HAITI", NAVY_TAG), "France 134–0 Haiti Vote", "1825 debt panel (Assembly)"),
        (render_korea_full, ("11 · S. KOREA", TEAL_TAG), "Kim Keon Hee 5-Yr Term", "Supreme Court upholds (AP)"),
        (render_hormuz_gaza_full, ("12 · MIDEAST", CRIMSON), "Gaza Force & Hormuz", "500-troop plan; tanker mine hit"),
    ]
    for idx, (fn, (ptxt, pcol), head, deck) in enumerate(row5_cards):
        art = fn(cw4, 172)
        paste_full_bleed_card(canvas, d, xs4[idx], 670, cw4, 172, art, scrim_172, ptxt, pcol, head, deck, f_pill, f_card_h, f_card_s)

    # 6. BAND 6: ULTRA-LEGIBLE DEEP-NAVY GLOBAL DISPATCHES (y: 848..1016, h=168)
    tx0, ty0, tw0, th0 = 10, 848, W - 20, 168
    d.rectangle((tx0, ty0, tx0 + tw0 - 1, ty0 + th0 - 1), fill=NAVY_MAST, outline=INK_DARK, width=1)
    d.line([(tx0, ty0 + 1), (tx0 + tw0 - 1, ty0 + 1)], fill=GOLD_ACCENT, width=2)

    hdr = "MORE VERIFIED 3 DECEMBER 2026 DISPATCHES  ·  28 SOURCED STORIES TOTAL"
    hb = d.textbbox((0, 0), hdr, font=f_tick_hdr)
    d.text((tx0 + 10 - hb[0], ty0 + 7 - hb[1]), hdr, font=f_tick_hdr, fill=GOLD_ACCENT)

    ticker_panels = [
        (
            tx0 + 6, ty0 + 30, 493, 64,
            [
                ("EUROPE:", "Denmark nuclear pact · Norway ousts Nobel chair (CNN)"),
                ("UK & EU:", "BBC Mideast review · €112B weather cost · EU fusion"),
            ],
        ),
        (
            tx0 + 505, ty0 + 30, 493, 64,
            [
                ("AMERICAS:", "Trump signs BAAJA energy act (AP) · US–Canada deal"),
                ("ECONOMY:", "3,000+ billionaires (UBS) · IMF 3.1% global growth"),
            ],
        ),
        (
            tx0 + 6, ty0 + 98, 493, 64,
            [
                ("AFRICA:", "Sudan CARE Darfur drone hit · S. Africa IDEA chair"),
                ("MIDEAST:", "West Bank outposts razed; Pope Leo · Beirut protests"),
            ],
        ),
        (
            tx0 + 505, ty0 + 98, 493, 64,
            [
                ("ASIA-PAC:", "APAC AI hub; Aus. $1.5k fee · China visa-free 2028"),
                ("GLOBAL:", "Sylhet fire · UN COP reset · U-17 Brazil–Morocco"),
            ],
        ),
    ]

    for px, py, pw, ph, lines in ticker_panels:
        d.rectangle((px, py, px + pw - 1, py + ph - 1), fill=NAVY_PANEL, outline=(59, 86, 122), width=1)
        max_lw = pw - 18
        for li, (lead, body) in enumerate(lines):
            ly = py + 8 + li * 28
            lb = d.textbbox((0, 0), lead + " ", font=f_tick_lead)
            lead_w = lb[2] - lb[0]
            bb = d.textbbox((0, 0), body, font=f_tick_body)
            total_w = lead_w + (bb[2] - bb[0])
            if total_w > max_lw:
                raise ValueError(f"Ticker overflow: '{lead} {body}' ({total_w} > {max_lw})")
            d.text((px + 9, ly), lead, font=f_tick_lead, fill=GOLD_TICK)
            d.text((px + 9 + lead_w, ly), body, font=f_tick_body, fill=(255, 255, 255))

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
        canvas = None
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
