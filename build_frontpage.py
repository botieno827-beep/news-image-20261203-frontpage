"""Build the V10 1024x1024 7-panel 100% AI gouache editorial front page for Thursday, 3 December 2026.

V10 eliminates all schematic vector icons and dense micro-text clutter in favor of
seven cohesive ink-and-gouache AI editorial paintings across all major world regions,
high-contrast typography over smooth dark bottom scrims, and razor-sharp 300px readability,
rendered at 2x (2048x2048) via headless browser and LANCZOS-downsampled to 1024x1024.
"""

import base64
import io
import subprocess
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parent
WORK_DIR = ROOT.parent / "work"
WORK_PANELS = WORK_DIR / "panels"
HTML_PATH = WORK_DIR / "frontpage_v10.html"
RAW_2X_PATH = WORK_DIR / "raw_v10_2x.png"
OUT_PNG = ROOT / "assets" / "entry.png"
OUT_JPG = ROOT / "assets" / "entry.jpg"
OUT_PREVIEW = WORK_DIR / "preview_300px_v10.png"

CHROME_PATHS = [
    Path(r"C:\Program Files\Google\Chrome\Application\chrome.exe"),
    Path(r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe"),
    Path(r"C:\Program Files\Microsoft\Edge\Application\msedge.exe"),
    Path(r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"),
]


def img_to_data_uri(path: Path) -> str:
    """Encode a panel image as a PNG data URI for crisp 2x headless rendering."""
    im = Image.open(path).convert("RGB")
    buf = io.BytesIO()
    im.save(buf, format="PNG", optimize=True)
    b64 = base64.b64encode(buf.getvalue()).decode("ascii")
    return f"data:image/png;base64,{b64}"


def build_html() -> str:
    """Generate the self-contained 1024x1024 HTML document for V10."""
    p1_kyiv = img_to_data_uri(WORK_PANELS / "p1_kyiv.jpg")
    p2_climate = img_to_data_uri(WORK_PANELS / "p2_climate.jpg")
    p3_mauritania = img_to_data_uri(WORK_PANELS / "p3_mauritania.jpg")
    p4_caracas = img_to_data_uri(WORK_PANELS / "p4_caracas.jpg")
    p5_nvidia = img_to_data_uri(WORK_PANELS / "p5_nvidia.jpg")
    p7_hormuz = img_to_data_uri(WORK_PANELS / "p7_hormuz.jpg")
    p8_india = img_to_data_uri(WORK_PANELS / "p8_india.jpg")

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8" />
<style>
  * {{
    box-sizing: border-box;
    margin: 0;
    padding: 0;
  }}
  html, body {{
    width: 1024px;
    height: 1024px;
    overflow: hidden;
    background: #0D1520;
    font-family: "Segoe UI", Arial, sans-serif;
    -webkit-font-smoothing: antialiased;
  }}
  .page {{
    width: 1024px;
    height: 1024px;
    background: #0D1520;
    display: flex;
    flex-direction: column;
  }}
  /* MASTHEAD: 92px total */
  .top-bar {{
    height: 56px;
    background: #0A1320;
    border-bottom: 1px solid #2A3B52;
    padding: 0 22px;
    display: flex;
    align-items: center;
    justify-content: space-between;
  }}
  .top-tag {{
    font-size: 15px;
    font-weight: 800;
    letter-spacing: 1.4px;
    color: #E2C27D;
    text-transform: uppercase;
    min-width: 155px;
  }}
  .top-tag.right {{
    text-align: right;
  }}
  .masthead-title {{
    font-family: Georgia, Cambria, "Times New Roman", serif;
    font-size: 42px;
    font-weight: 700;
    letter-spacing: 2.5px;
    color: #FAF7F0;
    line-height: 1;
    text-shadow: 0 2px 8px rgba(0, 0, 0, 0.5);
  }}
  .date-banner {{
    height: 36px;
    background: linear-gradient(90deg, #A31621 0%, #C81E2B 50%, #A31621 100%);
    border-bottom: 1px solid #7C1018;
    display: flex;
    align-items: center;
    justify-content: center;
  }}
  .date-text {{
    font-family: "Segoe UI", "Arial Black", Arial, sans-serif;
    font-size: 23px;
    font-weight: 900;
    letter-spacing: 2.2px;
    color: #FFFFFF;
    line-height: 1;
    text-shadow: 0 1px 3px rgba(0, 0, 0, 0.45);
  }}
  /* GALLERY GRID: 932px height */
  .grid-wrap {{
    width: 1024px;
    height: 932px;
    padding: 8px;
    display: flex;
    flex-direction: column;
    gap: 8px;
    background: #0D1520;
  }}
  .row-2 {{
    display: flex;
    gap: 8px;
    width: 1008px;
  }}
  .row-3 {{
    display: flex;
    gap: 9px;
    width: 1008px;
  }}
  .row-hero {{
    height: 314px;
  }}
  .row-mid {{
    height: 292px;
  }}
  .row-bot {{
    height: 294px;
  }}
  .panel-wide {{
    width: 500px;
    height: 100%;
  }}
  .panel-tri {{
    width: 330px;
    height: 100%;
  }}
  .card {{
    position: relative;
    border: 1.5px solid #2A394D;
    border-radius: 4px;
    overflow: hidden;
    background: #09111B;
  }}
  .card img.art {{
    position: absolute;
    inset: 0;
    width: 100%;
    height: 100%;
    object-fit: cover;
    display: block;
  }}
  .scrim {{
    position: absolute;
    inset: 0;
    background: linear-gradient(
      to top,
      rgba(5, 10, 18, 0.97) 0%,
      rgba(5, 10, 18, 0.87) 34%,
      rgba(5, 10, 18, 0.34) 54%,
      rgba(5, 10, 18, 0.0) 70%
    );
    pointer-events: none;
  }}
  .pill {{
    position: absolute;
    top: 10px;
    left: 10px;
    padding: 4px 9px;
    border-radius: 3px;
    font-size: 12px;
    font-weight: 800;
    letter-spacing: 0.9px;
    color: #FFFFFF;
    text-transform: uppercase;
    box-shadow: 0 2px 6px rgba(0, 0, 0, 0.55);
    line-height: 1.1;
  }}
  .caption {{
    position: absolute;
    left: 13px;
    right: 13px;
    bottom: 11px;
    display: flex;
    flex-direction: column;
    gap: 4px;
  }}
  .hl-hero {{
    font-family: Georgia, Cambria, "Times New Roman", serif;
    font-size: 28px;
    font-weight: 700;
    line-height: 1.12;
    color: #FFFFFF;
    text-shadow: 0 2px 6px rgba(0, 0, 0, 0.9);
  }}
  .hl-mid {{
    font-family: Georgia, Cambria, "Times New Roman", serif;
    font-size: 26px;
    font-weight: 700;
    line-height: 1.13;
    color: #FFFFFF;
    text-shadow: 0 2px 6px rgba(0, 0, 0, 0.9);
  }}
  .hl-tri {{
    font-family: Georgia, Cambria, "Times New Roman", serif;
    font-size: 21.5px;
    font-weight: 700;
    line-height: 1.14;
    color: #FFFFFF;
    text-shadow: 0 2px 6px rgba(0, 0, 0, 0.92);
  }}
  .sub-hero {{
    font-size: 15px;
    font-weight: 600;
    line-height: 1.2;
    color: #E8EEF6;
    text-shadow: 0 1px 4px rgba(0, 0, 0, 0.9);
  }}
  .sub-mid {{
    font-size: 14.5px;
    font-weight: 600;
    line-height: 1.2;
    color: #E6EDF5;
    text-shadow: 0 1px 4px rgba(0, 0, 0, 0.9);
  }}
  .sub-tri {{
    font-size: 13.5px;
    font-weight: 600;
    line-height: 1.2;
    color: #E6EDF5;
    text-shadow: 0 1px 4px rgba(0, 0, 0, 0.9);
  }}
  .temp-badge {{
    position: absolute;
    right: 26px;
    top: 109px;
    background: #FFFFFF;
    color: #B91C1C;
    font-family: "Segoe UI", Arial, sans-serif;
    font-size: 17px;
    font-weight: 900;
    padding: 3px 9px;
    border-radius: 4px;
    box-shadow: 0 2px 8px rgba(0, 0, 0, 0.65);
    border: 1.5px solid #B91C1C;
    line-height: 1.05;
  }}
</style>
</head>
<body>
<div class="page">
  <header class="top-bar">
    <div class="top-tag">GLOBAL EDITION</div>
    <div class="masthead-title">WORLD NEWS</div>
    <div class="top-tag right">7 LEAD STORIES</div>
  </header>
  <div class="date-banner">
    <div class="date-text">THURSDAY, 3 DECEMBER 2026</div>
  </div>

  <main class="grid-wrap">
    <!-- ROW 1: 2 HERO PANELS -->
    <div class="row-2 row-hero">
      <section class="card panel-wide">
        <img class="art" src="{p1_kyiv}" style="object-position: center 45%;" alt="Kyiv" />
        <div class="scrim"></div>
        <div class="pill" style="background:#B91C1C;">EUROPE · WAR</div>
        <div class="caption">
          <div class="hl-hero">Kyiv Hit in Missile Wave</div>
          <div class="sub-hero">Mall struck, blasts near German Embassy (AP)</div>
        </div>
      </section>

      <section class="card panel-wide">
        <img class="art" src="{p2_climate}" style="object-position: center 42%;" alt="Climate" />
        <div class="scrim"></div>
        <div class="pill" style="background:#C2410C;">GLOBAL · CLIMATE</div>
        <div class="temp-badge">+2.05°C</div>
        <div class="caption">
          <div class="hl-hero">Copernicus: Nov. Tops +2°C</div>
          <div class="sub-hero">First month past +2.05°C; El Niño warning</div>
        </div>
      </section>
    </div>

    <!-- ROW 2: 2 WIDE FEATURE PANELS -->
    <div class="row-2 row-mid">
      <section class="card panel-wide">
        <img class="art" src="{p3_mauritania}" style="object-position: center 42%;" alt="Mauritania" />
        <div class="scrim"></div>
        <div class="pill" style="background:#0369A1;">AFRICA · MIGRATION</div>
        <div class="caption">
          <div class="hl-mid">220+ Dead Off Mauritania</div>
          <div class="sub-mid">Migrant boat capsizes in Atlantic (IOM)</div>
        </div>
      </section>

      <section class="card panel-wide">
        <img class="art" src="{p4_caracas}" style="object-position: center 44%;" alt="Caracas" />
        <div class="scrim"></div>
        <div class="pill" style="background:#0F766E;">AMERICAS · POLITICS</div>
        <div class="caption">
          <div class="hl-mid">González Back in Caracas</div>
          <div class="sub-mid">Ends two-year exile in Venezuela (AJ)</div>
        </div>
      </section>
    </div>

    <!-- ROW 3: 3 FEATURE PANELS -->
    <div class="row-3 row-bot">
      <section class="card panel-tri">
        <img class="art" src="{p5_nvidia}" style="object-position: center 35%;" alt="Senate" />
        <div class="scrim"></div>
        <div class="pill" style="background:#15803D;">U.S. · TECH &amp; TRADE</div>
        <div class="caption">
          <div class="hl-tri">Nvidia CEO Faces Senate</div>
          <div class="sub-tri">Grilled on China AI chip exports (AP)</div>
        </div>
      </section>

      <section class="card panel-tri">
        <img class="art" src="{p7_hormuz}" style="object-position: center 46%;" alt="Hormuz" />
        <div class="scrim"></div>
        <div class="pill" style="background:#B45309;">MIDDLE EAST · SECURITY</div>
        <div class="caption">
          <div class="hl-tri">Hormuz &amp; Saudi Strikes</div>
          <div class="sub-tri">Tanker hits mine; Houthi attack kills 4</div>
        </div>
      </section>

      <section class="card panel-tri">
        <img class="art" src="{p8_india}" style="object-position: center 32%;" alt="India" />
        <div class="scrim"></div>
        <div class="pill" style="background:#4338CA;">SOUTH ASIA · DEMOCRACY</div>
        <div class="caption">
          <div class="hl-tri">India Passes 850-Seat Bill</div>
          <div class="sub-tri">33% women's quota clears parliament</div>
        </div>
      </section>
    </div>
  </main>
</div>
</body>
</html>
"""


def find_browser() -> str:
    for p in CHROME_PATHS:
        if p.exists():
            return str(p)
    raise FileNotFoundError("No Chrome or Edge executable found for headless rendering")


def render_with_chrome(html_path: Path, raw_2x: Path, browser: str) -> None:
    cmd = [
        browser,
        "--headless=new",
        "--disable-gpu",
        "--no-sandbox",
        "--hide-scrollbars",
        "--force-device-scale-factor=2",
        "--window-size=1024,1120",
        f"--screenshot={raw_2x}",
        html_path.resolve().as_uri(),
    ]
    res = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
    if res.returncode != 0 or not raw_2x.exists():
        raise RuntimeError(f"Headless browser failed ({res.returncode}): {res.stderr}")


def build() -> None:
    WORK_DIR.mkdir(parents=True, exist_ok=True)
    OUT_PNG.parent.mkdir(parents=True, exist_ok=True)
    browser = find_browser()

    html = build_html()
    HTML_PATH.write_text(html, encoding="utf-8")
    if RAW_2X_PATH.exists():
        RAW_2X_PATH.unlink()

    render_with_chrome(HTML_PATH, RAW_2X_PATH, browser)
    raw = Image.open(RAW_2X_PATH).convert("RGB")
    rw, rh = raw.size
    if rw < 2048 or rh < 2048:
        raise RuntimeError(f"Unexpected 2x screenshot size {rw}x{rh}; expected >= 2048x2048")
    cropped = raw.crop((0, 0, 2048, 2048))
    final_img = cropped.resize((1024, 1024), Image.Resampling.LANCZOS)

    final_img.save(OUT_PNG, format="PNG", optimize=True, compress_level=9)
    png_bytes = OUT_PNG.stat().st_size
    if png_bytes <= 1_048_576:
        if OUT_JPG.exists():
            OUT_JPG.unlink()
        print(f"Saved lossless PNG {OUT_PNG} ({png_bytes} bytes, 1024x1024)")
    else:
        print(f"PNG exceeded 1 MiB ({png_bytes} bytes); saving 4:4:4 JPEG...")
        OUT_PNG.unlink()
        saved_ok = False
        for q in (94, 92, 90):
            final_img.save(OUT_JPG, format="JPEG", quality=q, optimize=True, progressive=False, subsampling=0)
            jpg_bytes = OUT_JPG.stat().st_size
            if jpg_bytes <= 950_000:
                print(f"Saved JPEG q={q} {OUT_JPG} ({jpg_bytes} bytes, 1024x1024)")
                saved_ok = True
                break
        if not saved_ok:
            jpg_bytes = OUT_JPG.stat().st_size
            assert jpg_bytes <= 1_048_576, f"JPEG exceeds 1 MiB: {jpg_bytes}"
            print(f"Saved JPEG {OUT_JPG} ({jpg_bytes} bytes, 1024x1024)")

    preview = final_img.resize((300, 300), Image.Resampling.LANCZOS)
    preview.save(OUT_PREVIEW, format="PNG")
    print(f"Saved preview {OUT_PREVIEW} ({OUT_PREVIEW.stat().st_size} bytes)")


if __name__ == "__main__":
    build()
