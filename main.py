"""Entrypoint for the 3 December 2026 world news front page entry.

Writes the pre-rendered front page image (PNG or JPEG) deterministically to
`/output/entry.png` (or `$MAKEFUN_OUTPUT_DIR/entry.png` outside the grading
container) using only the Python 3.13 standard library.
"""

import os
import shutil
import struct
import sys
from pathlib import Path

MAX_BYTES = 1_048_576
MAX_WIDTH = 1024
MAX_HEIGHT = 1024


def png_dimensions(data: bytes) -> tuple[int, int] | None:
    """Return (width, height) from PNG IHDR chunk, or None if invalid."""
    if len(data) < 33 or data[:8] != b"\x89PNG\r\n\x1a\n":
        return None
    if data[12:16] != b"IHDR":
        return None
    if b"IEND" not in data[-16:]:
        return None
    width, height = struct.unpack(">II", data[16:24])
    return (width, height)


def jpeg_dimensions(data: bytes) -> tuple[int, int] | None:
    """Return (width, height) from JPEG SOF marker, or None if invalid."""
    if len(data) < 4 or data[:3] != b"\xff\xd8\xff":
        return None
    if not data.endswith(b"\xff\xd9"):
        return None
    pos = 2
    n = len(data)
    while pos + 4 <= n:
        if data[pos] != 0xFF:
            return None
        marker = data[pos + 1]
        if marker == 0xFF:
            pos += 1
            continue
        if marker == 0x01 or 0xD0 <= marker <= 0xD8:
            pos += 2
            continue
        if marker in (0xD9, 0xDA):
            return None
        if pos + 4 > n:
            return None
        seg_len = struct.unpack(">H", data[pos + 2 : pos + 4])[0]
        if seg_len < 2 or pos + 2 + seg_len > n:
            return None
        if 0xC0 <= marker <= 0xCF and marker not in (0xC4, 0xC8, 0xCC):
            if pos + 9 > n:
                return None
            height, width = struct.unpack(">HH", data[pos + 5 : pos + 9])
            return (width, height)
        pos += 2 + seg_len
    return None


def main() -> int:
    assets_dir = Path(__file__).resolve().parent / "assets"
    src = assets_dir / "entry.png"
    if not src.exists():
        src = assets_dir / "entry.jpg"
    if not src.exists():
        print("error: neither assets/entry.png nor assets/entry.jpg exists", file=sys.stderr)
        return 1

    raw = src.read_bytes()
    size = len(raw)
    if size > MAX_BYTES:
        print(f"error: {src.name} is {size} bytes (max {MAX_BYTES})", file=sys.stderr)
        return 1

    dims = png_dimensions(raw) or jpeg_dimensions(raw)
    if dims is None:
        print(f"error: {src.name} is not a complete valid PNG or JPEG", file=sys.stderr)
        return 1
    w, h = dims
    if w < 1 or h < 1 or w > MAX_WIDTH or h > MAX_HEIGHT:
        print(f"error: {src.name} is {w}x{h} (max {MAX_WIDTH}x{MAX_HEIGHT})", file=sys.stderr)
        return 1

    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    out_dir.mkdir(parents=True, exist_ok=True)
    dst = out_dir / "entry.png"
    tmp = out_dir / ".entry.png.tmp"
    shutil.copyfile(src, tmp)
    try:
        os.chmod(tmp, 0o644)
    except OSError:
        pass
    os.replace(tmp, dst)
    try:
        os.chmod(dst, 0o644)
    except OSError:
        pass
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
