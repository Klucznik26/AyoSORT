# SPDX-License-Identifier: GPL-3.0-only
# Copyright (C) 2026 Marek Zubrzycki (Klucznik MZ)
"""Technical image classification, independent of manual quality categories."""
from pathlib import Path

from PIL import Image, UnidentifiedImageError

AUTO_MODES = ("format", "orientation", "ratio", "size", "alpha", "animation")
RATIOS = ((1, 1), (4, 3), (3, 2), (5, 4), (16, 9), (16, 10), (21, 9), (2, 1))
UNKNOWN = "Unknown"


def ratio_bucket(width: int, height: int) -> str:
    if min(width, height) <= 0:
        return UNKNOWN
    pairs = RATIOS + tuple((b, a) for a, b in RATIOS if a != b)
    actual = width / height
    a, b = min(pairs, key=lambda pair: abs(actual / (pair[0] / pair[1]) - 1))
    return f"{a}x{b}" if abs(actual / (a / b) - 1) <= 0.01 else "Other"


def size_bucket(size: int) -> str:
    # Decimal MB, disjoint ranges.
    if size < 1_000_000:
        return "Under-1-MB"
    if size < 5_000_000:
        return "1-5-MB"
    if size < 10_000_000:
        return "5-10-MB"
    return "10-MB-and-over"


def classify_image(path: Path, mode: str) -> str:
    if mode not in AUTO_MODES:
        raise ValueError(f"Unknown sorting mode: {mode}")
    if mode == "size":
        return size_bucket(path.stat().st_size)
    try:
        with Image.open(path) as image:
            if mode == "format":
                # Use detected format, not a possibly misleading filename.
                name = (image.format or "").upper()
                return name if name and name.isascii() and name.isalnum() else UNKNOWN
            if mode in ("orientation", "ratio"):
                width, height = image.size
                if image.getexif().get(274) in (5, 6, 7, 8):
                    width, height = height, width
                if mode == "ratio":
                    return ratio_bucket(width, height)
                return "Square" if width == height else "Landscape" if width > height else "Portrait"
            if mode == "animation":
                # A multipage TIFF/ICO is not an animation.
                if image.format in ("GIF", "PNG", "WEBP", "AVIF", "FLI", "MPO"):
                    if image.format != "MPO" and getattr(image, "is_animated", False):
                        return "Animated"
                return "Static"
            # Inspect real alpha values in every frame, including palette
            # transparency. A fully opaque RGBA image remains Opaque.
            for index in range(getattr(image, "n_frames", 1)):
                image.seek(index)
                if "A" in image.getbands() or "a" in image.getbands() or "transparency" in image.info:
                    if image.convert("RGBA").getchannel("A").getextrema()[0] < 255:
                        return "Transparent"
            return "Opaque"
    except (UnidentifiedImageError, OSError, ValueError, SyntaxError, EOFError, Image.DecompressionBombError):
        return UNKNOWN
