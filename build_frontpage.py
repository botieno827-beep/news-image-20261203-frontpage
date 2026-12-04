"""Build the V9 1024x1024 museum-grade archival world news front page for Thursday, 3 December 2026.

V9 elevates all 11 bespoke inline SVG editorial illustrations (#3-#13) and the 6-continent
World Dispatch Map with rich layered gradients, atmospheric haze, architectural shell/column
detail, reflections, glowing bokeh, and zero-overlap map routing — paired with V8's proven
300px-proof jet-black-on-ivory typography, 24h UTC timeline, and 191px 2-column World Wire,
rendered at 2x (2048x2048) via headless Chrome and downsampled to 1024x1024 lossless PNG.
"""

import base64
import io
import subprocess
from pathlib import Path
from PIL import Image, ImageFilter

ROOT = Path(__file__).resolve().parent
WORK_DIR = ROOT.parent / "work"
WORK_PANELS = WORK_DIR / "panels"
HTML_PATH = WORK_DIR / "frontpage_v9.html"
RAW_2X_PATH = WORK_DIR / "raw_v9_2x.png"
OUT_PNG = ROOT / "assets" / "entry.png"
OUT_JPG = ROOT / "assets" / "entry.jpg"
OUT_PREVIEW = WORK_DIR / "preview_300px_v9.png"

CHROME_PATHS = [
    Path(r"C:\Program Files\Google\Chrome\Application\chrome.exe"),
    Path(r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe"),
    Path(r"C:\Program Files\Microsoft\Edge\Application\msedge.exe"),
    Path(r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"),
]


def img_to_data_uri(path: Path, median_trim: bool = False) -> str:
    im = Image.open(path).convert("RGB")
    if median_trim:
        im = im.filter(ImageFilter.MedianFilter(size=3))
    buf = io.BytesIO()
    im.save(buf, format="PNG", optimize=True)
    b64 = base64.b64encode(buf.getvalue()).decode("ascii")
    return f"data:image/png;base64,{b64}"


# ---------------------------------------------------------------------------
# 11 Museum-Grade Layered Smooth-Bezier Inline SVG Editorial Scenes (#3 - #13)
# ---------------------------------------------------------------------------

def svg_beijing() -> str:
    return """<svg viewBox="0 0 244 100" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <linearGradient id="bj-bg" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#3E0C12"/><stop offset="55%" stop-color="#891A21"/><stop offset="100%" stop-color="#510E14"/>
    </linearGradient>
    <radialGradient id="bj-glow" cx="50%" cy="42%" r="48%">
      <stop offset="0%" stop-color="#FFE08A" stop-opacity="0.78"/><stop offset="100%" stop-color="#FFE08A" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="bj-col" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="#DD5542"/><stop offset="45%" stop-color="#9B1D22"/><stop offset="100%" stop-color="#4A090D"/>
    </linearGradient>
    <linearGradient id="bj-shaft" x1="0" y1="0" x2="0.4" y2="1">
      <stop offset="0%" stop-color="#FFE7A8" stop-opacity="0.30"/><stop offset="100%" stop-color="#FFE7A8" stop-opacity="0"/>
    </linearGradient>
    <linearGradient id="bj-carpet" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#C6222B"/><stop offset="100%" stop-color="#740F15"/>
    </linearGradient>
  </defs>
  <rect width="244" height="100" fill="url(#bj-bg)"/>
  <rect x="64" y="20" width="116" height="68" fill="#6A0F15"/>
  <path d="M74,20 C76,50 74,70 76,88 M90,20 C88,50 90,70 88,88 M106,20 C108,50 106,70 108,88 M136,20 C134,50 136,70 134,88 M152,20 C154,50 152,70 154,88 M168,20 C166,50 168,70 166,88" stroke="#45080C" stroke-width="3" fill="none" opacity="0.58"/>
  <polygon points="56,18 102,18 136,88 74,88" fill="url(#bj-shaft)"/>
  <polygon points="188,18 142,18 108,88 170,88" fill="url(#bj-shaft)"/>
  <!-- Ornate ceiling rafters & gold frieze -->
  <rect x="0" y="0" width="244" height="14" fill="#460B11"/>
  <g stroke="#B8873B" stroke-width="1.2" opacity="0.72">
    <line x1="22" y1="2" x2="22" y2="13"/><line x1="48" y1="2" x2="48" y2="13"/><line x1="74" y1="2" x2="74" y2="13"/>
    <line x1="100" y1="2" x2="100" y2="13"/><line x1="144" y1="2" x2="144" y2="13"/><line x1="170" y1="2" x2="170" y2="13"/>
    <line x1="196" y1="2" x2="196" y2="13"/><line x1="222" y1="2" x2="222" y2="13"/>
  </g>
  <rect x="0" y="14" width="244" height="4" fill="#E3B354"/>
  <rect x="0" y="18" width="244" height="2" fill="#2A090D"/>
  <!-- Shaded crimson columns with brass bases -->
  <rect x="12" y="20" width="15" height="68" fill="url(#bj-col)"/><rect x="10" y="85" width="19" height="4" rx="1" fill="#D4A449"/>
  <rect x="40" y="20" width="14" height="68" fill="url(#bj-col)"/><rect x="38" y="85" width="18" height="4" rx="1" fill="#D4A449"/>
  <rect x="190" y="20" width="14" height="68" fill="url(#bj-col)"/><rect x="188" y="85" width="18" height="4" rx="1" fill="#D4A449"/>
  <rect x="217" y="20" width="15" height="68" fill="url(#bj-col)"/><rect x="215" y="85" width="19" height="4" rx="1" fill="#D4A449"/>
  <!-- Golden emblem with inner star highlight -->
  <circle cx="122" cy="39" r="35" fill="url(#bj-glow)"/>
  <circle cx="122" cy="36" r="11.5" fill="#E6B655"/>
  <circle cx="122" cy="36" r="8" fill="#9B1820" stroke="#F8D987" stroke-width="1.2"/>
  <polygon points="122,30 123.7,34.4 128.4,34.6 124.7,37.5 126,42 122,39.4 118,42 119.3,37.5 115.6,34.6 120.3,34.4" fill="#F9DB8B"/>
  <!-- Ceremonial flags -->
  <line x1="80" y1="22" x2="80" y2="86" stroke="#DFB459" stroke-width="1.8"/>
  <path d="M80,25 Q99,31 96,46 Q89,60 80,62 Z" fill="#CC212A"/>
  <line x1="164" y1="22" x2="164" y2="86" stroke="#DFB459" stroke-width="1.8"/>
  <path d="M164,25 Q145,31 148,46 Q155,60 164,62 Z" fill="#CC212A"/>
  <!-- Warm glowing palace lanterns -->
  <circle cx="33" cy="37" r="15" fill="url(#bj-glow)"/>
  <line x1="33" y1="20" x2="33" y2="30" stroke="#DFB459" stroke-width="1.3"/>
  <ellipse cx="33" cy="37" rx="5.5" ry="7.8" fill="#EF5530"/>
  <ellipse cx="33" cy="37" rx="2.8" ry="4.2" fill="#FFE48A"/>
  <circle cx="211" cy="37" r="15" fill="url(#bj-glow)"/>
  <line x1="211" y1="20" x2="211" y2="30" stroke="#DFB459" stroke-width="1.3"/>
  <ellipse cx="211" cy="37" rx="5.5" ry="7.8" fill="#EF5530"/>
  <ellipse cx="211" cy="37" rx="2.8" ry="4.2" fill="#FFE48A"/>
  <!-- Dais carpet & rim-lit summit silhouettes -->
  <polygon points="42,88 202,88 220,100 24,100" fill="url(#bj-carpet)"/>
  <line x1="52" y1="88" x2="192" y2="88" stroke="#F0C775" stroke-width="1" opacity="0.6"/>
  <circle cx="101" cy="53" r="5.6" fill="#171921" stroke="#F3CB7A" stroke-width="1"/>
  <path d="M91,88 L94,61 Q101,58 108,61 L111,88 Z" fill="#171921"/>
  <circle cx="143" cy="53" r="5.6" fill="#171921" stroke="#F3CB7A" stroke-width="1"/>
  <path d="M133,88 L136,61 Q143,58 150,61 L153,88 Z" fill="#171921"/>
  <path d="M107,66 L122,70 L137,66" stroke="#171921" stroke-width="4" stroke-linecap="round" fill="none"/>
  <ellipse cx="122" cy="70" rx="3.2" ry="2.2" fill="#F0C775" opacity="0.45"/>
</svg>"""


def svg_mauritania() -> str:
    return """<svg viewBox="0 0 244 100" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <linearGradient id="mr-sky" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#1E396B"/><stop offset="52%" stop-color="#9A7269"/><stop offset="100%" stop-color="#EB944F"/>
    </linearGradient>
    <radialGradient id="mr-sun" cx="38%" cy="40%" r="38%">
      <stop offset="0%" stop-color="#FFF2B4"/><stop offset="42%" stop-color="#FFD072" stop-opacity="0.7"/><stop offset="100%" stop-color="#FFD072" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="mr-beam" x1="0" y1="0" x2="1" y2="0.4">
      <stop offset="0%" stop-color="#FFF6BE" stop-opacity="0.78"/><stop offset="100%" stop-color="#FFF6BE" stop-opacity="0.06"/>
    </linearGradient>
  </defs>
  <rect width="244" height="100" fill="url(#mr-sky)"/>
  <!-- Layered dusk cloud strata -->
  <path d="M12,18 Q55,10 98,17 Q130,22 162,15 L154,23 Q96,26 12,18 Z" fill="#F6C89E" opacity="0.34"/>
  <path d="M120,28 Q166,20 220,27 Q234,29 244,25 L244,33 Q176,35 120,28 Z" fill="#F4BA8A" opacity="0.32"/>
  <circle cx="92" cy="40" r="46" fill="url(#mr-sun)"/>
  <!-- Saharan dunes -->
  <path d="M128,52 Q178,32 244,43 L244,58 L120,58 Z" fill="#E4BF87"/>
  <path d="M178,37 Q210,43 244,43 L244,56 L160,56 Z" fill="#B68955" opacity="0.72"/>
  <!-- Patrol ship + mast + radar + searchlight -->
  <polygon points="16,52 55,52 59,44 23,44" fill="#172336"/>
  <rect x="29" y="36" width="16" height="8" rx="1" fill="#F3F5F9"/>
  <line x1="36" y1="29" x2="36" y2="36" stroke="#D8DFEA" stroke-width="1.3"/>
  <polygon points="45,40 198,64 112,79" fill="url(#mr-beam)"/>
  <circle cx="44" cy="40" r="2.7" fill="#FFF9D2"/>
  <!-- Atlantic swells with shimmering golden sun reflection -->
  <path d="M0,53 Q40,48 80,53 T160,53 T244,53 L244,100 L0,100 Z" fill="#214E78"/>
  <path d="M0,53 Q40,48 80,53 T160,53 T244,53" stroke="#D3EAFC" stroke-width="1.4" fill="none"/>
  <g stroke="#FFE09C" stroke-width="1.2" opacity="0.58">
    <line x1="74" y1="59" x2="104" y2="59"/><line x1="80" y1="63" x2="100" y2="63"/>
  </g>
  <path d="M0,66 Q42,61 84,66 T168,66 T244,66 L244,100 L0,100 Z" fill="#173C61"/>
  <path d="M0,66 Q42,61 84,66 T168,66 T244,66" stroke="#C8E3FA" stroke-width="1.3" fill="none"/>
  <!-- Capsized ochre pirogue with plank shading & surf -->
  <path d="M106,71 Q136,51 180,61 L184,74 Z" fill="#C67538"/>
  <path d="M110,72 Q136,58 176,65 L180,74 Z" fill="#8C4B20" opacity="0.55"/>
  <path d="M106,71 Q136,51 180,61" stroke="#FFEDBF" stroke-width="1.8" fill="none"/>
  <path d="M126,64 L129,72 M140,61 L143,72 M154,61 L157,72 M167,63 L169,72" stroke="#683718" stroke-width="1.4"/>
  <path d="M0,81 Q44,76 88,81 T176,81 T244,81 L244,100 L0,100 Z" fill="#102C49"/>
  <path d="M0,81 Q44,76 88,81 T176,81 T244,81" stroke="#B6D9F5" stroke-width="1.2" fill="none"/>
  <path d="M0,92 Q46,88 92,92 T184,92 T244,92 L244,100 L0,100 Z" fill="#091D35"/>
</svg>"""


def svg_venezuela() -> str:
    return """<svg viewBox="0 0 244 100" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <linearGradient id="vz-sky" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#3782C2"/><stop offset="100%" stop-color="#DCEAE3"/>
    </linearGradient>
    <radialGradient id="vz-sun" cx="82%" cy="20%" r="30%">
      <stop offset="0%" stop-color="#FFF7CE"/><stop offset="100%" stop-color="#FFF7CE" stop-opacity="0"/>
    </radialGradient>
  </defs>
  <rect width="244" height="100" fill="url(#vz-sky)"/>
  <circle cx="200" cy="20" r="34" fill="url(#vz-sun)"/>
  <path d="M22,16 Q48,8 78,15 Q102,10 124,18 L112,22 Q68,24 22,16 Z" fill="#FFFFFF" opacity="0.45"/>
  <!-- Misty Avila ridges -->
  <path d="M0,62 Q36,34 68,45 Q106,18 144,35 Q188,16 244,33 L244,74 L0,74 Z" fill="#2A5844"/>
  <path d="M0,66 Q56,46 110,52 Q172,36 244,48 L244,76 L0,76 Z" fill="#437A58"/>
  <rect x="0" y="56" width="244" height="14" fill="#E8F0EA" opacity="0.16"/>
  <!-- Aircraft & airstairs -->
  <path d="M0,27 L66,30 Q78,32 82,38 L74,44 L0,44 Z" fill="#F5F2EB"/>
  <g fill="#2C4E78" opacity="0.65">
    <circle cx="14" cy="33" r="1.4"/><circle cx="22" cy="33.3" r="1.4"/><circle cx="30" cy="33.6" r="1.4"/><circle cx="38" cy="34" r="1.4"/><circle cx="46" cy="34.3" r="1.4"/>
  </g>
  <rect x="0" y="36" width="75" height="3.2" fill="#1C4B8E"/>
  <path d="M64,44 L72,44 L72,48 L80,48 L80,52 L88,52 L88,56 L96,56 L96,60 L104,60 L104,65 L64,65 Z" fill="#CCCAC0" opacity="0.92"/>
  <line x1="65" y1="40" x2="108" y2="68" stroke="#36404D" stroke-width="1.4"/>
  <!-- Returning leader -->
  <circle cx="72" cy="35" r="3.4" fill="#D5AD90"/>
  <rect x="68.5" y="39" width="7" height="12" rx="1.5" fill="#182334"/>
  <line x1="75" y1="42" x2="82" y2="34" stroke="#182334" stroke-width="2.4" stroke-linecap="round"/>
  <!-- Tarmac & rippling Venezuelan flags with star arc -->
  <rect x="0" y="67" width="244" height="33" fill="#262C36"/>
  <g>
    <line x1="126" y1="39" x2="126" y2="82" stroke="#1E2028" stroke-width="1.3"/>
    <rect x="126" y="39" width="32" height="6.5" fill="#F4C82B"/><rect x="126" y="45.5" width="32" height="6.5" fill="#1842A0"/><rect x="126" y="52" width="32" height="6.5" fill="#CE232B"/>
    <path d="M137,49 Q142,46.5 147,49" stroke="#FFFFFF" stroke-width="1" stroke-dasharray="1.2,1.3" fill="none"/>
    <line x1="164" y1="32" x2="164" y2="82" stroke="#1E2028" stroke-width="1.3"/>
    <rect x="164" y="32" width="36" height="7" fill="#F4C82B"/><rect x="164" y="39" width="36" height="7" fill="#1842A0"/><rect x="164" y="46" width="36" height="7" fill="#CE232B"/>
    <path d="M176,43 Q182,40.3 188,43" stroke="#FFFFFF" stroke-width="1.1" stroke-dasharray="1.3,1.4" fill="none"/>
    <line x1="205" y1="39" x2="205" y2="82" stroke="#1E2028" stroke-width="1.3"/>
    <rect x="205" y="39" width="32" height="6.5" fill="#F4C82B"/><rect x="205" y="45.5" width="32" height="6.5" fill="#1842A0"/><rect x="205" y="52" width="32" height="6.5" fill="#CE232B"/>
    <path d="M216,49 Q221,46.5 226,49" stroke="#FFFFFF" stroke-width="1" stroke-dasharray="1.2,1.3" fill="none"/>
  </g>
  <!-- Cheering crowd with raised hands -->
  <path d="M98,100 L102,75 Q106,71 110,75 L112,86 L116,73 Q120,69 124,73 L127,86 L132,74 Q136,70 140,74 L144,86 L149,73 Q153,69 157,73 L161,86 L166,74 Q170,70 174,74 L179,86 L184,73 Q188,69 192,73 L196,86 L201,74 Q205,70 209,74 L214,86 L219,73 Q223,69 227,73 L233,100 Z" fill="#13161E"/>
  <g stroke="#13161E" stroke-width="2" stroke-linecap="round">
    <line x1="115" y1="74" x2="112" y2="66"/><line x1="138" y1="74" x2="141" y2="65"/><line x1="158" y1="73" x2="160" y2="64"/><line x1="190" y1="73" x2="188" y2="65"/>
  </g>
</svg>"""


def svg_nvidia() -> str:
    return """<svg viewBox="0 0 244 100" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <linearGradient id="nv-bg" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#0F1B2C"/><stop offset="100%" stop-color="#223B43"/>
    </linearGradient>
    <radialGradient id="nv-glow" cx="50%" cy="44%" r="40%">
      <stop offset="0%" stop-color="#4EEB9B" stop-opacity="0.64"/><stop offset="100%" stop-color="#4EEB9B" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="nv-col" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="#EFE7D5" stop-opacity="0.45"/><stop offset="60%" stop-color="#D4C9B1" stop-opacity="0.3"/><stop offset="100%" stop-color="#8C8474" stop-opacity="0.22"/>
    </linearGradient>
    <linearGradient id="nv-cone" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#D2FFE5" stop-opacity="0.24"/><stop offset="100%" stop-color="#D2FFE5" stop-opacity="0"/>
    </linearGradient>
  </defs>
  <rect width="244" height="100" fill="url(#nv-bg)"/>
  <circle cx="122" cy="44" r="58" fill="url(#nv-glow)"/>
  <polygon points="94,0 150,0 180,74 64,74" fill="url(#nv-cone)"/>
  <g stroke="#54EA9E" stroke-width="1.3" opacity="0.58" fill="none">
    <path d="M0,18 L78,18 L92,13 M244,18 L166,18 L152,13"/>
    <path d="M0,35 L78,35 L92,30 M244,35 L166,35 L152,30"/>
    <path d="M0,52 L78,52 L92,47 M244,52 L166,52 L152,47"/>
  </g>
  <rect x="20" y="0" width="14" height="74" fill="url(#nv-col)"/>
  <rect x="52" y="0" width="14" height="74" fill="url(#nv-col)"/>
  <rect x="178" y="0" width="14" height="74" fill="url(#nv-col)"/>
  <rect x="210" y="0" width="14" height="74" fill="url(#nv-col)"/>
  <!-- Silicon wafer die -->
  <rect x="92" y="13" width="60" height="54" rx="5" fill="#0F4732" stroke="#6CF2AA" stroke-width="1.8"/>
  <rect x="99" y="20" width="46" height="40" rx="3" fill="#1B7A52" stroke="#AEFCD4" stroke-width="1"/>
  <rect x="108" y="27" width="28" height="24" rx="2" fill="#105B3D" stroke="#85F5BB" stroke-width="0.8" opacity="0.85"/>
  <g stroke="#E6C067" stroke-width="1.6">
    <line x1="104" y1="8" x2="104" y2="13"/><line x1="113" y1="8" x2="113" y2="13"/><line x1="122" y1="8" x2="122" y2="13"/><line x1="131" y1="8" x2="131" y2="13"/><line x1="140" y1="8" x2="140" y2="13"/>
    <line x1="87" y1="23" x2="92" y2="23"/><line x1="87" y1="32" x2="92" y2="32"/><line x1="87" y1="41" x2="92" y2="41"/><line x1="87" y1="50" x2="92" y2="50"/>
    <line x1="152" y1="23" x2="157" y2="23"/><line x1="152" y1="32" x2="157" y2="32"/><line x1="152" y1="41" x2="157" y2="41"/><line x1="152" y1="50" x2="157" y2="50"/>
  </g>
  <!-- Witness silhouette -->
  <circle cx="122" cy="40" r="8" fill="#15171D" stroke="#EFE4CC" stroke-width="1.2"/>
  <polygon points="99,78 109,50 135,50 145,78" fill="#12141A"/>
  <polygon points="117,50 122,63 127,50" fill="#3B404C"/>
  <!-- Mahogany witness desk & brass mics -->
  <rect x="0" y="74" width="244" height="26" fill="#522616"/>
  <rect x="0" y="74" width="244" height="4" fill="#9A5331"/>
  <rect x="0" y="78" width="244" height="1.2" fill="#D8AF5E" opacity="0.55"/>
  <line x1="102" y1="74" x2="111" y2="57" stroke="#DFC994" stroke-width="1.7"/>
  <circle cx="111" cy="56" r="2.6" fill="#20222A" stroke="#DFC994" stroke-width="0.9"/>
  <line x1="142" y1="74" x2="133" y2="57" stroke="#DFC994" stroke-width="1.7"/>
  <circle cx="133" cy="56" r="2.6" fill="#20222A" stroke="#DFC994" stroke-width="0.9"/>
</svg>"""


def svg_nepal() -> str:
    return """<svg viewBox="0 0 244 100" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <linearGradient id="np-sky" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#15234A"/><stop offset="100%" stop-color="#7991BA"/>
    </linearGradient>
    <radialGradient id="np-alpen" cx="62%" cy="18%" r="48%">
      <stop offset="0%" stop-color="#FFC696" stop-opacity="0.45"/><stop offset="100%" stop-color="#FFC696" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="np-lamp" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="#FFE894" stop-opacity="0.95"/><stop offset="55%" stop-color="#FFB944" stop-opacity="0.35"/><stop offset="100%" stop-color="#FFE68E" stop-opacity="0"/>
    </radialGradient>
  </defs>
  <rect width="244" height="100" fill="url(#np-sky)"/>
  <circle cx="150" cy="18" r="76" fill="url(#np-alpen)"/>
  <polygon points="0,66 36,24 56,36 86,14 116,58" fill="#465E86"/>
  <polygon points="74,62 126,9 162,36 194,60" fill="#526B96"/>
  <polygon points="148,64 198,17 220,32 244,23 244,66" fill="#435B82"/>
  <!-- Rose-gold alpenglow right slopes & snow caps -->
  <polygon points="86,14 102,36 116,58 88,31" fill="#A98598" opacity="0.4"/>
  <polygon points="126,9 147,33 162,36 129,29" fill="#B58E9E" opacity="0.42"/>
  <polygon points="36,24 22,40 38,36 52,35" fill="#F4F6FB"/>
  <polygon points="86,14 69,36 88,31 102,36" fill="#F9F4F6"/>
  <polygon points="126,9 104,35 129,29 147,33" fill="#FCF6F4"/>
  <polygon points="198,17 177,38 200,32 217,36" fill="#F6F4FA"/>
  <!-- Valley mist -->
  <rect x="0" y="47" width="244" height="15" fill="#DAE4F4" opacity="0.22"/>
  <polygon points="0,52 96,70 0,88" fill="#2A3634"/>
  <polygon points="244,48 148,70 244,88" fill="#222E2C"/>
  <polygon points="88,65 156,65 198,100 46,100" fill="#7D634F"/>
  <path d="M16,38 Q122,58 228,38" stroke="#1E2028" stroke-width="1.2" fill="none"/>
  <g>
    <rect x="28" y="40" width="12" height="10" fill="#2562BA" transform="rotate(6 28 40)"/>
    <rect x="49" y="43" width="12" height="10" fill="#F2EFE6" transform="rotate(4 49 43)"/>
    <rect x="70" y="45" width="12" height="10" fill="#CD2F2F" transform="rotate(2 70 45)"/>
    <rect x="91" y="47" width="12" height="10" fill="#288B4D"/>
    <rect x="112" y="48" width="12" height="10" fill="#EEBA2E"/>
    <rect x="133" y="47" width="12" height="10" fill="#2562BA"/>
    <rect x="154" y="45" width="12" height="10" fill="#F2EFE6" transform="rotate(-2 154 45)"/>
    <rect x="175" y="43" width="12" height="10" fill="#CD2F2F" transform="rotate(-4 175 43)"/>
    <rect x="196" y="40" width="12" height="10" fill="#288B4D" transform="rotate(-6 196 40)"/>
  </g>
  <rect x="0" y="72" width="244" height="28" fill="#13151C"/>
  <g>
    <circle cx="40" cy="79" r="12" fill="url(#np-lamp)"/><polygon points="36,82 44,82 42,85 38,85" fill="#DBA94F"/><path d="M40,73 Q42,79 40,81 Q38,79 40,73 Z" fill="#FFF09A"/>
    <circle cx="67" cy="79" r="12" fill="url(#np-lamp)"/><polygon points="63,82 71,82 69,85 65,85" fill="#DBA94F"/><path d="M67,73 Q69,79 67,81 Q65,79 67,73 Z" fill="#FFF09A"/>
    <circle cx="94" cy="79" r="12" fill="url(#np-lamp)"/><polygon points="90,82 98,82 96,85 92,85" fill="#DBA94F"/><path d="M94,73 Q96,79 94,81 Q92,79 94,73 Z" fill="#FFF09A"/>
    <circle cx="122" cy="79" r="12" fill="url(#np-lamp)"/><polygon points="118,82 126,82 124,85 120,85" fill="#DBA94F"/><path d="M122,73 Q124,79 122,81 Q120,79 122,73 Z" fill="#FFF09A"/>
    <circle cx="150" cy="79" r="12" fill="url(#np-lamp)"/><polygon points="146,82 154,82 152,85 148,85" fill="#DBA94F"/><path d="M150,73 Q152,79 150,81 Q148,79 150,73 Z" fill="#FFF09A"/>
    <circle cx="177" cy="79" r="12" fill="url(#np-lamp)"/><polygon points="173,82 181,82 179,85 175,85" fill="#DBA94F"/><path d="M177,73 Q179,79 177,81 Q175,79 177,73 Z" fill="#FFF09A"/>
    <circle cx="204" cy="79" r="12" fill="url(#np-lamp)"/><polygon points="200,82 208,82 206,85 202,85" fill="#DBA94F"/><path d="M204,73 Q206,79 204,81 Q202,79 204,73 Z" fill="#FFF09A"/>
  </g>
</svg>"""


def svg_riyadh() -> str:
    return """<svg viewBox="0 0 244 100" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <linearGradient id="ry-sky" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#0D1633"/><stop offset="72%" stop-color="#4A3253"/><stop offset="100%" stop-color="#6A4561"/>
    </linearGradient>
    <radialGradient id="ry-boom" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="#FFF2AE"/><stop offset="42%" stop-color="#F86C32" stop-opacity="0.88"/><stop offset="100%" stop-color="#F86C32" stop-opacity="0"/>
    </radialGradient>
  </defs>
  <rect width="244" height="100" fill="url(#ry-sky)"/>
  <rect x="0" y="68" width="244" height="32" fill="#2B2139"/>
  <!-- City towers with warm glass reflections -->
  <g fill="#191D33">
    <rect x="18" y="54" width="22" height="46"/><rect x="52" y="45" width="24" height="55"/>
    <rect x="156" y="41" width="26" height="59"/><rect x="190" y="50" width="24" height="50"/><rect x="219" y="57" width="18" height="43"/>
  </g>
  <g stroke="#A6C0EE" stroke-width="1.1" opacity="0.52">
    <line x1="22" y1="60" x2="36" y2="60"/><line x1="22" y1="67" x2="36" y2="67"/><line x1="56" y1="52" x2="72" y2="52"/><line x1="56" y1="59" x2="72" y2="59"/><line x1="56" y1="66" x2="72" y2="66"/>
    <line x1="160" y1="48" x2="178" y2="48"/><line x1="160" y1="56" x2="178" y2="56"/><line x1="194" y1="57" x2="210" y2="57"/><line x1="194" y1="65" x2="210" y2="65"/>
  </g>
  <!-- Smoke plumes from debris hit -->
  <circle cx="176" cy="43" r="14" fill="#9A9CA8" opacity="0.45"/>
  <circle cx="185" cy="36" r="12" fill="#8C8E9B" opacity="0.5"/>
  <circle cx="169" cy="47" r="6" fill="#F88632"/>
  <!-- Iconic Kingdom Centre tower -->
  <polygon points="90,100 96,14 120,14 126,100" fill="#36486E"/>
  <polygon points="90,100 96,14 108,14 105,100" fill="#546DA0" opacity="0.6"/>
  <path d="M99,18 Q108,52 117,18 Z" fill="#181E3B"/>
  <rect x="97" y="16" width="22" height="3.2" fill="#E4EEFF"/>
  <!-- Intercept trajectory, spark trail & mid-air burst -->
  <path d="M32,82 Q108,-6 172,34" stroke="#FFE288" stroke-width="3.2" fill="none" stroke-linecap="round"/>
  <path d="M32,82 Q108,-6 172,34" stroke="#FFFFFF" stroke-width="1.3" fill="none" stroke-linecap="round"/>
  <path d="M38,76 Q108,-4 166,30" stroke="#FFB85C" stroke-width="1" stroke-dasharray="2,4" fill="none" opacity="0.8"/>
  <circle cx="172" cy="34" r="24" fill="url(#ry-boom)"/>
  <circle cx="172" cy="34" r="6.5" fill="#FFF7C4"/>
</svg>"""


def svg_india() -> str:
    return """<svg viewBox="0 0 244 100" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <linearGradient id="in-sky" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#294068"/><stop offset="100%" stop-color="#E5AA64"/>
    </linearGradient>
    <radialGradient id="in-sun" cx="50%" cy="46%" r="44%">
      <stop offset="0%" stop-color="#FFD87D" stop-opacity="0.6"/><stop offset="100%" stop-color="#FFD87D" stop-opacity="0"/>
    </radialGradient>
  </defs>
  <rect width="244" height="100" fill="url(#in-sky)"/>
  <path d="M24,18 Q72,10 120,17 Q168,11 218,19 L204,25 Q120,27 24,18 Z" fill="#FFE0B4" opacity="0.34"/>
  <circle cx="122" cy="46" r="70" fill="url(#in-sun)"/>
  <rect x="0" y="54" width="244" height="8" fill="#EF8B3B" opacity="0.68"/>
  <rect x="0" y="62" width="244" height="8" fill="#F7F3E8" opacity="0.68"/>
  <rect x="0" y="70" width="244" height="30" fill="#207C46" opacity="0.74"/>
  <!-- Parliament dome & colonnade depth -->
  <ellipse cx="122" cy="40" rx="58" ry="20" fill="#A87451"/>
  <ellipse cx="116" cy="36" rx="44" ry="13" fill="#C48F68" opacity="0.65"/>
  <rect x="34" y="42" width="176" height="44" fill="#DCAC7D"/>
  <rect x="34" y="44" width="176" height="7" fill="#9E6341" opacity="0.45"/>
  <rect x="29" y="37" width="186" height="7" fill="#BF7E56"/>
  <g fill="#F4DFC0">
    <rect x="44" y="46" width="6" height="36"/><rect x="63" y="46" width="6" height="36"/><rect x="82" y="46" width="6" height="36"/>
    <rect x="101" y="46" width="6" height="36"/><rect x="120" y="46" width="6" height="36"/><rect x="139" y="46" width="6" height="36"/>
    <rect x="158" y="46" width="6" height="36"/><rect x="177" y="46" width="6" height="36"/><rect x="196" y="46" width="6" height="36"/>
  </g>
  <path d="M84,84 A38,38 0 0,1 160,84" stroke="#FFE28F" stroke-width="3.2" fill="none"/>
  <path d="M94,84 A28,28 0 0,1 150,84" stroke="#FFC75A" stroke-width="3.2" fill="none"/>
  <path d="M104,84 A18,18 0 0,1 140,84" stroke="#B81D24" stroke-width="3.2" fill="none"/>
  <rect x="0" y="84" width="244" height="16" fill="#1C1614"/>
</svg>"""


def svg_france_haiti() -> str:
    return """<svg viewBox="0 0 244 100" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <linearGradient id="fh-sky" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#17284B"/><stop offset="100%" stop-color="#96746D"/>
    </linearGradient>
    <radialGradient id="fh-glow" cx="74%" cy="46%" r="38%">
      <stop offset="0%" stop-color="#F4CA70" stop-opacity="0.64"/><stop offset="100%" stop-color="#F4CA70" stop-opacity="0"/>
    </radialGradient>
  </defs>
  <rect width="244" height="100" fill="url(#fh-sky)"/>
  <circle cx="180" cy="46" r="58" fill="url(#fh-glow)"/>
  <polygon points="14,33 68,15 122,33" fill="#DDD2BF"/>
  <polygon points="24,31 68,18 112,31" fill="#C4B8A5"/>
  <rect x="20" y="33" width="96" height="44" fill="#C9BDAA"/>
  <rect x="20" y="34" width="96" height="5" fill="#9E9281" opacity="0.5"/>
  <g fill="#EFE7D8">
    <rect x="30" y="36" width="6" height="38"/><rect x="47" y="36" width="6" height="38"/><rect x="65" y="36" width="6" height="38"/>
    <rect x="83" y="36" width="6" height="38"/><rect x="101" y="36" width="6" height="38"/>
  </g>
  <rect x="0" y="74" width="244" height="26" fill="#132744"/>
  <!-- Gleaming golden scales + crimson wax-sealed 1825 scroll -->
  <line x1="180" y1="18" x2="180" y2="68" stroke="#E8C26A" stroke-width="2.6"/>
  <circle cx="180" cy="18" r="2.6" fill="#FFF0B8"/>
  <line x1="149" y1="29" x2="211" y2="29" stroke="#E8C26A" stroke-width="2.4"/>
  <path d="M151,29 L142,50 M151,29 L160,50" stroke="#E8C26A" stroke-width="1.3"/>
  <path d="M139,50 A12,9 0 0,0 163,50 Z" fill="#DDA94C"/>
  <path d="M209,29 L200,50 M209,29 L218,50" stroke="#E8C26A" stroke-width="1.3"/>
  <path d="M197,50 A12,9 0 0,0 221,50 Z" fill="#DDA94C"/>
  <rect x="132" y="65" width="94" height="16" rx="4" fill="#F2E4C2" stroke="#5A3B1E" stroke-width="1.3"/>
  <path d="M142,71 L206,71 M142,75 L194,75" stroke="#8C6D46" stroke-width="1.2"/>
  <circle cx="215" cy="73" r="3.6" fill="#B81D24"/>
</svg>"""


def svg_korea() -> str:
    return """<svg viewBox="0 0 206 100" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <linearGradient id="kr-sky" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#122342"/><stop offset="100%" stop-color="#587394"/>
    </linearGradient>
    <radialGradient id="kr-glow" cx="50%" cy="46%" r="45%">
      <stop offset="0%" stop-color="#ECC76E" stop-opacity="0.52"/><stop offset="100%" stop-color="#ECC76E" stop-opacity="0"/>
    </radialGradient>
  </defs>
  <rect width="206" height="100" fill="url(#kr-sky)"/>
  <circle cx="103" cy="46" r="58" fill="url(#kr-glow)"/>
  <polygon points="48,22 103,8 158,22" fill="#C4C2B9"/>
  <circle cx="103" cy="15" r="4.5" fill="#DFB65A"/>
  <rect x="24" y="25" width="158" height="50" fill="#CECCC4"/>
  <rect x="20" y="21" width="166" height="5" fill="#A6A69E"/>
  <g fill="#EBE6DA">
    <rect x="34" y="27" width="6" height="46"/><rect x="58" y="27" width="6" height="46"/><rect x="82" y="27" width="6" height="46"/>
    <rect x="118" y="27" width="6" height="46"/><rect x="142" y="27" width="6" height="46"/><rect x="166" y="27" width="6" height="46"/>
  </g>
  <g fill="#F4D794" opacity="0.7">
    <rect x="44" y="34" width="6" height="24"/><rect x="68" y="34" width="6" height="24"/><rect x="132" y="34" width="6" height="24"/><rect x="156" y="34" width="6" height="24"/>
  </g>
  <!-- Courthouse steps & rosewood gavel -->
  <rect x="16" y="72" width="174" height="3" fill="#B5B2AA"/>
  <rect x="0" y="75" width="206" height="25" fill="#221712"/>
  <ellipse cx="103" cy="77" rx="22" ry="5" fill="#9A592E"/>
  <line x1="108" y1="54" x2="146" y2="71" stroke="#A66232" stroke-width="5.5" stroke-linecap="round"/>
  <rect x="87" y="45" width="32" height="15" rx="3" fill="#8A4B24"/>
  <rect x="89" y="47" width="28" height="4" fill="#B36B3B" opacity="0.6"/>
  <rect x="97" y="45" width="12" height="15" fill="#E3BA5E"/>
</svg>"""


def svg_hormuz_gaza() -> str:
    return """<svg viewBox="0 0 206 100" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <linearGradient id="hg-sky" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#111A36"/><stop offset="100%" stop-color="#78443A"/>
    </linearGradient>
    <radialGradient id="hg-fire" cx="50%" cy="52%" r="44%">
      <stop offset="0%" stop-color="#FFD068"/><stop offset="45%" stop-color="#F26022" stop-opacity="0.88"/><stop offset="100%" stop-color="#F26022" stop-opacity="0"/>
    </radialGradient>
  </defs>
  <rect width="206" height="100" fill="url(#hg-sky)"/>
  <circle cx="104" cy="54" r="50" fill="url(#hg-fire)"/>
  <path d="M0,58 Q74,46 146,53 L206,49 L206,62 L0,62 Z" fill="#9A7A59"/>
  <rect x="28" y="39" width="8" height="19" fill="#2A3446"/>
  <circle cx="32" cy="39" r="4.2" fill="#8CE0FF"/>
  <rect x="0" y="60" width="206" height="40" fill="#10253E"/>
  <path d="M0,76 Q46,72 92,76 T184,76 T206,76 L206,100 L0,100 Z" fill="#0A1A2E"/>
  <!-- Shimmering fire reflection on water -->
  <g stroke="#FFA84E" stroke-width="1.2" opacity="0.55">
    <line x1="88" y1="78" x2="124" y2="78"/><line x1="94" y1="83" x2="118" y2="83"/>
  </g>
  <!-- Oil tanker + plumes + flame -->
  <polygon points="56,72 162,72 172,62 62,62" fill="#1C202C"/>
  <rect x="136" y="49" width="18" height="13" fill="#E3DFD4"/>
  <circle cx="102" cy="48" r="12" fill="#282832" opacity="0.88"/>
  <circle cx="91" cy="39" r="14" fill="#2E2E3A" opacity="0.74"/>
  <circle cx="79" cy="29" r="16" fill="#353542" opacity="0.56"/>
  <ellipse cx="107" cy="57" rx="12" ry="9" fill="#EF5822"/>
  <ellipse cx="107" cy="59" rx="6.5" ry="5" fill="#FFD864"/>
</svg>"""


def svg_economy_apac() -> str:
    return """<svg viewBox="0 0 206 100" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <linearGradient id="ec-sky" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#132B52"/><stop offset="100%" stop-color="#E29558"/>
    </linearGradient>
    <radialGradient id="ec-sun" cx="68%" cy="46%" r="45%">
      <stop offset="0%" stop-color="#FFE290" stop-opacity="0.74"/><stop offset="100%" stop-color="#FFE290" stop-opacity="0"/>
    </radialGradient>
  </defs>
  <rect width="206" height="100" fill="url(#ec-sky)"/>
  <circle cx="140" cy="46" r="58" fill="url(#ec-sun)"/>
  <g fill="#1F3458">
    <rect x="12" y="34" width="17" height="36"/><rect x="33" y="25" width="19" height="45"/>
    <rect x="56" y="38" width="16" height="32"/><rect x="76" y="30" width="16" height="40"/>
  </g>
  <g stroke="#F8D88A" stroke-width="1.2" opacity="0.62">
    <line x1="15" y1="41" x2="26" y2="41"/><line x1="15" y1="48" x2="26" y2="48"/>
    <line x1="36" y1="33" x2="49" y2="33"/><line x1="36" y1="41" x2="49" y2="41"/><line x1="36" y1="49" x2="49" y2="49"/>
    <line x1="79" y1="38" x2="89" y2="38"/><line x1="79" y1="46" x2="89" y2="46"/>
  </g>
  <rect x="0" y="66" width="206" height="34" fill="#102746"/>
  <!-- Sydney Opera House sunlit sails + inner shadow ribs -->
  <polygon points="104,68 198,68 190,74 112,74" fill="#463E39"/>
  <path d="M108,68 Q126,28 142,68 Z" fill="#F6F2EA"/>
  <path d="M126,38 Q134,54 142,68 L131,68 Z" fill="#CBC4BA" opacity="0.65"/>
  <path d="M128,68 Q150,20 167,68 Z" fill="#FAF6EE"/>
  <path d="M150,32 Q158,52 167,68 L154,68 Z" fill="#CBC4BA" opacity="0.65"/>
  <path d="M153,68 Q172,32 184,68 Z" fill="#F2EDE4"/>
  <path d="M172,68 Q186,44 194,68 Z" fill="#E8E2D7"/>
  <!-- Golden growth trajectory -->
  <polyline points="16,58 48,49 82,53 118,34 152,27 188,16" fill="none" stroke="#FFD660" stroke-width="2.9" stroke-linecap="round" stroke-linejoin="round"/>
  <g fill="#FFF5C4">
    <circle cx="16" cy="58" r="2.7"/><circle cx="48" cy="49" r="2.7"/><circle cx="82" cy="53" r="2.7"/>
    <circle cx="118" cy="34" r="2.7"/><circle cx="152" cy="27" r="2.7"/><circle cx="188" cy="16" r="3.4"/>
  </g>
  <g stroke="#FFD88C" stroke-width="1" opacity="0.48">
    <line x1="126" y1="79" x2="174" y2="79"/><line x1="132" y1="84" x2="168" y2="84"/><line x1="138" y1="89" x2="162" y2="89"/>
  </g>
</svg>"""


def svg_world_map() -> str:
    def xy(lon: float, lat: float) -> tuple[float, float]:
        return ((lon + 180.0) / 360.0 * 362.0, (86.0 - lat) / 146.0 * 144.0)

    def poly_pts(coords: list[tuple[float, float]]) -> str:
        return " ".join(f"{xy(lon, lat)[0]:.1f},{xy(lon, lat)[1]:.1f}" for lon, lat in coords)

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
    land_svg = "\n    ".join(
        f'<polygon points="{poly_pts(c)}" fill="#EFE4C8" stroke="#182436" stroke-width="0.9"/>'
        for c in continents
    )

    ex1, ey1 = xy(-165, 0)
    ex2, ey2 = xy(-95, 0)

    # Zero-overlap pins 1..13 across all 6 continents
    pins = [
        (1, 31.0, 52.0, 2, -4, "#B81D24"),
        (2, -135.0, 0.0, 0, 0, "#C46014"),
        (3, 115.0, 40.0, 0, 0, "#B81D24"),
        (4, -18.0, 17.5, -3, 0, "#183A6A"),
        (5, -66.9, 10.5, -2, 2, "#106A6A"),
        (6, -77.0, 38.9, -2, -2, "#127046"),
        (7, 87.5, 30.0, 4, -4, "#C46014"),
        (8, 48.0, 21.0, 3, 5, "#B81D24"),
        (9, 75.5, 18.5, -4, 5, "#C46014"),
        (10, 2.5, 47.0, -3, -2, "#183A6A"),
        (11, 130.5, 35.0, 6, 4, "#106A6A"),
        (12, 35.0, 32.0, -2, -1, "#B81D24"),
        (13, 146.0, -28.0, 0, -2, "#127046"),
    ]
    pins_svg = []
    for num, lon, lat, ox, oy, col in pins:
        px, py = xy(lon, lat)
        px += ox
        py += oy
        pins_svg.append(
            f'<g><circle cx="{px:.1f}" cy="{py:.1f}" r="7.6" fill="#FFFFFF" stroke="#0E1520" stroke-width="0.6"/>'
            f'<circle cx="{px:.1f}" cy="{py:.1f}" r="6.4" fill="{col}"/>'
            f'<text x="{px:.1f}" y="{py + 2.8:.1f}" text-anchor="middle" font-family="Segoe UI, Arial, sans-serif" font-size="8.2" font-weight="900" fill="#FFFFFF">{num}</text></g>'
        )

    px_f, py_f = xy(2.5, 47.0)
    hx_h, hy_h = xy(-72.3, 18.5)
    sn_x, sn_y = xy(-17.4, 14.7)
    cn_x, cn_y = xy(-15.4, 28.1)
    grid_lines = "".join(f'<line x1="{xy(lon,0)[0]:.1f}" y1="0" x2="{xy(lon,0)[0]:.1f}" y2="144" stroke="#2D537B" stroke-width="0.6" opacity="0.55"/>' for lon in range(-150, 180, 30))
    grid_lines += "".join(f'<line x1="0" y1="{xy(0,lat)[1]:.1f}" x2="362" y2="{xy(0,lat)[1]:.1f}" stroke="#2D537B" stroke-width="{1.0 if lat==0 else 0.6}" opacity="0.65"/>' for lat in [-30, 0, 30])

    return f"""<svg viewBox="0 0 362 144" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <linearGradient id="wm-bg" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#15375B"/><stop offset="100%" stop-color="#0D223B"/>
    </linearGradient>
    <filter id="wm-halo" x="-5%" y="-5%" width="110%" height="110%">
      <feDropShadow dx="0" dy="0" stdDeviation="2.5" flood-color="#5AA8E8" flood-opacity="0.45"/>
    </filter>
  </defs>
  <rect width="362" height="144" fill="url(#wm-bg)"/>
  {grid_lines}
  <g filter="url(#wm-halo)">{land_svg}</g>
  <rect x="{ex1:.1f}" y="{ey1 - 3.6:.1f}" width="{ex2 - ex1:.1f}" height="7.2" rx="3.6" fill="#E34C2A" fill-opacity="0.76" stroke="#FFD68A" stroke-width="0.8"/>
  <text x="{(ex1+ex2)/2:.1f}" y="{ey1 + 12.0:.1f}" text-anchor="middle" font-family="Segoe UI, Arial, sans-serif" font-size="6.4" font-weight="800" fill="#FFD68A" letter-spacing="0.4">EL NIÑO</text>
  <path d="M{px_f:.1f},{py_f:.1f} Q{(px_f+hx_h)/2+4:.1f},{(py_f+hy_h)/2+8:.1f} {hx_h:.1f},{hy_h:.1f}" stroke="#ECC772" stroke-width="1.1" fill="none" stroke-dasharray="2.5,2"/>
  <path d="M{sn_x:.1f},{sn_y:.1f} L{cn_x:.1f},{cn_y:.1f}" stroke="#9CE0FF" stroke-width="1.1" fill="none" stroke-dasharray="1.8,1.6"/>
  <circle cx="{hx_h:.1f}" cy="{hy_h:.1f}" r="2.8" fill="#ECC772"/>
  {''.join(pins_svg)}
</svg>"""


def build_html(median_heroes: bool = False) -> str:
    hero1_uri = img_to_data_uri(WORK_PANELS / "p1_kyiv.jpg", median_trim=median_heroes)
    hero2_uri = img_to_data_uri(WORK_PANELS / "p2_climate.jpg", median_trim=median_heroes)

    band3 = [
        ("3 · EAST ASIA", "#B81D24", svg_beijing(), "Kim Ends Beijing Talks", "Dec 1–3 Xi Jinping talks (AP)"),
        ("4 · AFRICA", "#183A6A", svg_mauritania(), "220+ Dead Off Mauritania", "Senegal–Spain boat sinks (IOM)"),
        ("5 · AMERICAS", "#106A6A", svg_venezuela(), "González Back in Caracas", "Ends 2-yr exile (Al Jazeera)"),
        ("6 · U.S. TECH", "#127046", svg_nvidia(), "Nvidia CEO Faces Senate", "3-hr China AI chip talks (AP)"),
    ]
    band4 = [
        ("7 · SOUTH ASIA", "#C46014", svg_nepal(), "Nepal Rules 3,915 Dead", "Dec 3 flood court ruling (CNN)"),
        ("8 · MIDEAST", "#B81D24", svg_riyadh(), "Houthi Strikes Hit Saudi", "Riyadh hit; 4 Syrian dead (Ind.)"),
        ("9 · INDIA", "#C46014", svg_india(), "India 850-Seat Quota Bill", "+33% women's quota (Hindu)"),
        ("10 · FRANCE–HAITI", "#183A6A", svg_france_haiti(), "France 134–0 Haiti Vote", "1825 debt panel (Assembly)"),
    ]
    band5 = [
        ("11 · S. KOREA", "#106A6A", svg_korea(), "Kim Keon Hee: 5 Yrs", "Supreme Court upholds (AP)"),
        ("12 · GAZA & GULF", "#B81D24", svg_hormuz_gaza(), "Gaza Plan & Hormuz", "500 troops (PBS); tanker hit"),
        ("13 · ECONOMY & APAC", "#127046", svg_economy_apac(), "IMF 3.1% & APAC Hub", "3,000+ billionaires (UBS); Aus"),
    ]

    def render_cards(items: list[tuple[str, str, str, str, str]], svg_h: int) -> str:
        out = []
        for pill, col, svg, head, deck in items:
            out.append(
                f"""<div class="card">
                  <div class="card-art" style="height:{svg_h}px">
                    {svg.replace('<svg ', '<svg preserveAspectRatio="xMidYMid slice" ', 1)}
                    <span class="pill" style="background:{col}">{pill}</span>
                  </div>
                  <div class="card-copy">
                    <div class="card-h">{head}</div>
                    <div class="card-d">{deck}</div>
                  </div>
                </div>"""
            )
        return "\n".join(out)

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  html, body {{
    width: 1024px; height: 1024px; overflow: hidden;
    background: #FAF6EE; color: #0E121A;
    font-family: "Segoe UI", Arial, sans-serif;
    -webkit-font-smoothing: antialiased;
  }}
  .page {{
    width: 1024px; height: 1024px;
    padding: 0;
    display: flex; flex-direction: column;
    background: #FAF6EE;
  }}
  /* Band 1: Masthead (h=76) */
  .mast-top {{
    height: 46px; background: #0F1A2B;
    border-top: 2px solid #D8B162; border-bottom: 1px solid #D8B162;
    display: flex; align-items: center; justify-content: space-between;
    padding: 0 14px;
  }}
  .mast-side {{
    color: #E5C57B; font-size: 12.2px; font-weight: 800;
    letter-spacing: 0.3px; line-height: 1.22; width: 300px; white-space: nowrap;
  }}
  .mast-side.right {{ text-align: right; }}
  .mast-title {{
    font-family: Georgia, "Times New Roman", serif;
    font-size: 39px; font-weight: 900; color: #FFFFFF;
    letter-spacing: 2px; line-height: 1;
  }}
  .mast-date {{
    height: 30px; background: #B51D24;
    display: flex; align-items: center; justify-content: space-between;
    padding: 0 14px; color: #FFFFFF;
  }}
  .mast-date-sub {{ font-size: 13px; font-weight: 800; letter-spacing: 0.5px; width: 200px; }}
  .mast-date-sub.right {{ text-align: right; }}
  .mast-date-main {{ font-size: 22px; font-weight: 900; letter-spacing: 0.9px; }}

  /* Shared section wrappers */
  .band {{ padding: 5px 10px 0 10px; }}
  .pill {{
    position: absolute; top: 5px; left: 6px;
    padding: 2px 6px; border-radius: 3px;
    font-size: 11.2px; font-weight: 800; color: #FFFFFF;
    letter-spacing: 0.25px; box-shadow: 0 1px 2px rgba(0,0,0,0.45);
  }}

  /* Band 2: Heroes (h=214 -> +5 top pad = 219) */
  .heroes {{ display: grid; grid-template-columns: 1fr 1fr; gap: 10px; height: 214px; }}
  .hero-card {{
    background: #FFFDF8; border: 1px solid #C5BA9F;
    border-bottom: 2px solid #B51D24;
    display: flex; flex-direction: column; overflow: hidden;
  }}
  .hero-art {{ position: relative; height: 142px; overflow: hidden; border-bottom: 1px solid #D5CCB6; }}
  .hero-art img {{ width: 100%; height: 100%; object-fit: cover; display: block; }}
  .hero-art.p1 img {{ object-position: 50% 45%; }}
  .hero-art.p2 img {{ object-position: 50% 44%; }}
  .callout {{
    position: absolute; top: 38px; right: 94px;
    background: #FFFFFF; color: #B51D24; border: 2px solid #B51D24;
    border-radius: 4px; padding: 1px 6px;
    font-size: 15.5px; font-weight: 900;
    box-shadow: 0 1px 3px rgba(0,0,0,0.45);
  }}
  .callout::after {{
    content: ""; position: absolute; right: -22px; top: 50%;
    width: 20px; height: 2px; background: #FFFFFF; transform: translateY(-50%);
  }}
  .hero-copy {{
    height: 70px; padding: 5px 10px 4px 10px;
    display: flex; flex-direction: column; justify-content: center;
    background: #FFFDF8;
  }}
  .hero-h {{
    font-family: Georgia, "Times New Roman", serif;
    font-size: 21.5px; font-weight: 900; color: #0B0F17;
    line-height: 1.1; white-space: nowrap; overflow: hidden;
  }}
  .hero-d {{
    font-size: 14px; font-weight: 700; color: #18202B;
    margin-top: 3px; white-space: nowrap; overflow: hidden;
  }}

  /* Bands 3 & 4: 4-col broadsheet cards (h=160 -> +5 pad = 165) */
  .grid4 {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: 8px; height: 160px; }}
  .card {{
    background: #FFFDF8; border: 1px solid #CEC4AC;
    display: flex; flex-direction: column; overflow: hidden;
  }}
  .card-art {{ position: relative; width: 100%; overflow: hidden; border-bottom: 1px solid #DCD4C0; }}
  .card-art svg {{ width: 100%; height: 100%; display: block; }}
  .card-copy {{
    flex: 1; padding: 4px 8px 4px 8px;
    display: flex; flex-direction: column; justify-content: center;
    background: #FFFDF8;
  }}
  .card-h {{
    font-family: Arial, "Segoe UI", sans-serif;
    font-size: 16px; font-weight: 900; color: #0B0F17; letter-spacing: -0.25px;
    line-height: 1.12; white-space: nowrap; overflow: hidden;
  }}
  .card-d {{
    font-size: 13px; font-weight: 700; color: #1B2430;
    margin-top: 3px; line-height: 1.12; white-space: nowrap; overflow: hidden;
  }}

  /* Band 5: 3 cards + wide map (h=160 -> +5 pad = 165) */
  .grid-b5 {{ display: grid; grid-template-columns: 218px 218px 218px 1fr; gap: 8px; height: 160px; }}
  .grid-b5 .card-h {{ font-size: 15.5px; letter-spacing: -0.2px; }}
  .grid-b5 .card-d {{ font-size: 12.5px; }}
  .map-card {{
    background: #0D223B; border: 1px solid #0E1724;
    display: flex; flex-direction: column; overflow: hidden; position: relative;
  }}
  .map-wrap {{ flex: 1; position: relative; overflow: hidden; }}
  .map-wrap svg {{ width: 100%; height: 100%; display: block; }}
  .map-foot {{
    height: 19px; background: #0F1A2B; border-top: 1px solid #D8B162;
    color: #F0CA74; font-size: 10.8px; font-weight: 800; letter-spacing: 0.3px;
    display: flex; align-items: center; justify-content: center;
  }}

  /* Band 6A: UTC Day Timeline (h=30 -> +5 pad = 35) */
  .timeline {{
    height: 30px; background: #101F35; border: 1px solid #0E1724;
    display: flex; align-items: center; justify-content: space-between;
    padding: 0 14px; color: #FFFFFF; font-size: 12.6px; font-weight: 800;
  }}
  .tl-lbl {{ color: #ECC772; letter-spacing: 0.4px; }}
  .tl-item {{ display: flex; align-items: center; gap: 6px; white-space: nowrap; }}
  .tl-dot {{ width: 7px; height: 7px; border-radius: 50%; background: #ECC772; display: inline-block; }}
  .tl-t {{ color: #ECC772; }}

  /* Band 6B: Bright Ivory 2-Col World Wire (h~186 -> exact fit to 1024px) */
  .wire-wrap {{
    margin: 5px 10px 8px 10px; flex: 1;
    background: #FFFDF8; border: 1px solid #BEB399; border-top: 2.5px solid #0F1A2B;
    display: flex; flex-direction: column; overflow: hidden;
  }}
  .wire-hdr {{
    height: 25px; background: #E8DEC8; border-bottom: 1px solid #C8BEA6;
    padding: 0 12px; display: flex; align-items: center; justify-content: space-between;
    font-size: 12.5px; font-weight: 900; color: #0F1A2B; letter-spacing: 0.3px;
  }}
  .wire-cols {{
    flex: 1; display: grid; grid-template-columns: 1fr 1fr;
    padding: 4px 0;
  }}
  .wire-col {{
    padding: 0 12px;
    display: flex; flex-direction: column; justify-content: space-around;
  }}
  .wire-col + .wire-col {{ border-left: 1px solid #C8BEA6; }}
  .w-row {{
    font-size: 13.5px; line-height: 1.18; color: #0B0F17; font-weight: 700;
    white-space: nowrap; overflow: hidden;
  }}
  .w-tag {{ font-weight: 900; margin-right: 4px; }}
  .c-red {{ color: #9E141B; }}
  .c-blue {{ color: #133B70; }}
  .c-green {{ color: #0F5E3A; }}
  .c-amber {{ color: #9E4909; }}
</style>
</head>
<body>
<div class="page">
  <!-- BAND 1: MASTHEAD -->
  <div class="mast-top">
    <div class="mast-side">6 CONTINENTS · 12 REGIONS<br>WAR · CLIMATE · DIPLOMACY · TECH</div>
    <div class="mast-title">WORLD NEWS</div>
    <div class="mast-side right">32 SOURCED STORIES · 13 SCENES<br>24H TIMELINE &amp; WORLD MAP</div>
  </div>
  <div class="mast-date">
    <div class="mast-date-sub">00:00–23:59 UTC</div>
    <div class="mast-date-main">THURSDAY, 3 DECEMBER 2026</div>
    <div class="mast-date-sub right">WORLD EDITION</div>
  </div>

  <!-- BAND 2: TWIN HERO STORIES -->
  <div class="band">
    <div class="heroes">
      <div class="hero-card">
        <div class="hero-art p1">
          <img src="{hero1_uri}" alt="Kyiv strikes">
          <span class="pill" style="background:#B81D24">1 · EUROPE · WAR</span>
        </div>
        <div class="hero-copy">
          <div class="hero-h">Kyiv Oasis Mall Hit in Strikes</div>
          <div class="hero-d">4 dead, 26 hurt at mall; 3-day toll 33+ (UN/AP)</div>
        </div>
      </div>
      <div class="hero-card">
        <div class="hero-art p2">
          <img src="{hero2_uri}" alt="Copernicus climate anomaly">
          <span class="pill" style="background:#C46014">2 · GLOBAL · CLIMATE</span>
          <span class="callout">+2.05°C</span>
        </div>
        <div class="hero-copy">
          <div class="hero-h">Nov. 2026 Hits +2.05°C Anomaly</div>
          <div class="hero-d">Prelim. Copernicus +2.05°C; WMO warns El Niño</div>
        </div>
      </div>
    </div>
  </div>

  <!-- BAND 3: CARDS #3-#6 -->
  <div class="band">
    <div class="grid4">
      {render_cards(band3, 94)}
    </div>
  </div>

  <!-- BAND 4: CARDS #7-#10 -->
  <div class="band">
    <div class="grid4">
      {render_cards(band4, 94)}
    </div>
  </div>

  <!-- BAND 5: CARDS #11-#13 + WIDE DISPATCH MAP -->
  <div class="band">
    <div class="grid-b5">
      {render_cards(band5, 94)}
      <div class="map-card">
        <div class="map-wrap">
          {svg_world_map().replace('<svg ', '<svg preserveAspectRatio="xMidYMid slice" ', 1)}
          <span class="pill" style="background:#0F1A2B">WORLD DISPATCH MAP</span>
        </div>
        <div class="map-foot">PINS 1–13 · ALL 6 CONTINENTS</div>
      </div>
    </div>
  </div>

  <!-- BAND 6A: 24-HOUR UTC DAY TIMELINE -->
  <div class="band">
    <div class="timeline">
      <span class="tl-lbl">3 DEC UTC:</span>
      <span class="tl-item"><span class="tl-dot"></span><span class="tl-t">02:00</span> Beijing</span>
      <span class="tl-item"><span class="tl-dot"></span><span class="tl-t">08:00</span> Kyiv</span>
      <span class="tl-item"><span class="tl-dot"></span><span class="tl-t">12:00</span> Paris</span>
      <span class="tl-item"><span class="tl-dot"></span><span class="tl-t">16:00</span> US Senate</span>
      <span class="tl-item"><span class="tl-dot"></span><span class="tl-t">21:00</span> Caracas</span>
    </div>
  </div>

  <!-- BAND 6B: BRIGHT IVORY 2-COLUMN WORLD WIRE (19 MORE VERIFIED STORIES) -->
  <div class="wire-wrap">
    <div class="wire-hdr">
      <span>AROUND THE WORLD · 19 MORE VERIFIED 3 DECEMBER 2026 DISPATCHES</span>
      <span>32 SOURCED STORIES TOTAL</span>
    </div>
    <div class="wire-cols">
      <div class="wire-col">
        <div class="w-row"><span class="w-tag c-blue">EUROPE:</span>Denmark nuclear pact · Norway ousts Nobel chair (CNN)</div>
        <div class="w-row"><span class="w-tag c-blue">UK / EU:</span>BBC Mideast review · €112B weather cost (ECB)</div>
        <div class="w-row"><span class="w-tag c-green">SCIENCE:</span>EU leads fusion research, China innovation, US invest</div>
        <div class="w-row"><span class="w-tag c-red">MIDEAST:</span>6 West Bank outposts razed; Pope Leo · Beirut protests</div>
        <div class="w-row"><span class="w-tag c-blue">AFRICA:</span>Sudan CARE Darfur drone hit · S. Africa IDEA chair 2027</div>
      </div>
      <div class="wire-col">
        <div class="w-row"><span class="w-tag c-green">U.S.:</span>Trump signs bipartisan BAAJA energy permitting act (AP)</div>
        <div class="w-row"><span class="w-tag c-green">TRADE:</span>U.S.–Canada interim deal · 8th U.S.–EU China Dialogue</div>
        <div class="w-row"><span class="w-tag c-amber">CLIMATE:</span>UN Stiell urges COP reset · IPCC sets 2027 AR7 budget</div>
        <div class="w-row"><span class="w-tag c-amber">ASIA-PAC:</span>Australia AU$1,500 fee · China visa-free through 2028</div>
        <div class="w-row"><span class="w-tag c-red">WORLD:</span>Sylhet mall fire (1 dead, 15 hurt) · U-17 Brazil–Morocco</div>
      </div>
    </div>
  </div>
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


def build(median_heroes: bool = False) -> None:
    WORK_DIR.mkdir(parents=True, exist_ok=True)
    OUT_PNG.parent.mkdir(parents=True, exist_ok=True)
    browser = find_browser()

    html = build_html(median_heroes=median_heroes)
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
        print(f"PNG exceeded 1 MiB ({png_bytes} bytes); trying median_heroes=True...")
        if not median_heroes:
            build(median_heroes=True)
            return
        OUT_PNG.unlink()
        final_img.save(OUT_JPG, format="JPEG", quality=95, optimize=True, progressive=False, subsampling=0)
        jpg_bytes = OUT_JPG.stat().st_size
        assert jpg_bytes <= 1_048_576, f"JPEG exceeds 1 MiB: {jpg_bytes}"
        print(f"Saved JPEG {OUT_JPG} ({jpg_bytes} bytes, 1024x1024)")

    preview = final_img.resize((300, 300), Image.Resampling.LANCZOS)
    preview.save(OUT_PREVIEW, format="PNG")
    print(f"Saved preview {OUT_PREVIEW} ({OUT_PREVIEW.stat().st_size} bytes)")


if __name__ == "__main__":
    build(median_heroes=False)
