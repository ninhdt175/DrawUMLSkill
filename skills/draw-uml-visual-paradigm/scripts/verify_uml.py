# -*- coding: utf-8 -*-
"""
Automated Visual Paradigm UML PNG verifier.

Checks each PNG file or directory of PNGs against strict DrawUMLSkill standards:
  1. Pure white background (#FFFFFF) with Visual Paradigm blue (#7ACFF5) shapes.
  2. Strict 3-color palette (#FFFFFF, #7ACFF5, #000000 + linear antialias blends only).
  3. Clean white outer margins (>= 8 px, no canvas border box or clipped shapes).
  4. Healthy vertical layout density (no excessive empty whitespace).

Usage:
  python verify_uml.py path/to/diagram.png
  python verify_uml.py path/to/figures_dir
"""

import glob
import os
import sys
from typing import List, Tuple
from PIL import Image


def _is_valid_vp_pixel(rgb: Tuple[int, int, int]) -> bool:
    r, g, b = rgb
    # Exact or grayscale antialias between #000000 and #FFFFFF
    if abs(r - g) <= 14 and abs(g - b) <= 14 and abs(r - b) <= 14:
        return True
    # Antialias blend between #7ACFF5 (122, 207, 245) and #FFFFFF or #000000
    if b >= g - 8 and g >= r - 8 and b >= r + 6:
        # Check distance to segment (#000000 -> #7ACFF5) or (#7ACFF5 -> #FFFFFF)
        # Segment 1: t * (122, 207, 245)
        t1 = b / 245.0
        if (abs(r - 122 * t1) <= 28 and abs(g - 207 * t1) <= 28):
            return True
        # Segment 2: (122, 207, 245) + t * (133, 48, 10)
        t2 = max(0.0, min(1.0, (r - 122.0) / 133.0))
        if (abs(g - (207 + 48 * t2)) <= 28 and abs(b - (245 + 10 * t2)) <= 28):
            return True
    return False


def verify_png(path: str, min_margin: int = 8) -> Tuple[bool, List[str]]:
    errors: List[str] = []
    img = Image.open(path).convert("RGB")
    w, h = img.size
    pixels = list(img.get_flattened_data())

    # 1. Presence of #7ACFF5 and off-palette check
    has_vp_blue = False
    off_palette = 0
    for rgb in pixels:
        if abs(rgb[0] - 122) <= 3 and abs(rgb[1] - 207) <= 3 and abs(rgb[2] - 245) <= 3:
            has_vp_blue = True
        if not _is_valid_vp_pixel(rgb):
            off_palette += 1

    if not has_vp_blue:
        errors.append("Missing Visual Paradigm blue (#7ACFF5) shape fill.")
    off_ratio = off_palette / max(1, len(pixels))
    if off_ratio > 0.001:
        errors.append(f"Off-palette pixels detected: {off_palette} ({off_ratio:.3%}).")

    # 2. Bounding box of non-white content -> margin & fill checks
    non_white = img.point(lambda p: 255 if p < 250 else 0).convert("L")
    bbox = non_white.getbbox()
    if bbox is None:
        errors.append("Image is completely blank white.")
    else:
        left, top, right, bottom = bbox
        m_left, m_top = left, top
        m_right, m_bottom = w - right, h - bottom
        if min(m_left, m_top, m_right, m_bottom) < min_margin:
            errors.append(
                f"Clipped or outer border detected (margins L={m_left}, T={m_top}, R={m_right}, B={m_bottom} < {min_margin}px)."
            )
        used_h = (bottom - top) / max(1, h)
        if used_h < 0.65:
            errors.append(f"Low vertical density: content fills only {used_h:.1%} of canvas height.")

    return (len(errors) == 0), errors


def collect_targets(args: List[str]) -> List[str]:
    files: List[str] = []
    for a in args:
        if os.path.isdir(a):
            files.extend(sorted(glob.glob(os.path.join(a, "**", "*.png"), recursive=True)))
        elif os.path.isfile(a):
            files.append(a)
        else:
            files.extend(sorted(glob.glob(a)))
    return files


def main(argv: List[str]) -> int:
    if not argv:
        print("Usage: python verify_uml.py <file_or_dir> [...]")
        return 2
    targets = collect_targets(argv)
    if not targets:
        print("No PNG files found.")
        return 2

    all_ok = True
    for p in targets:
        ok, errs = verify_png(p)
        status = "PASS" if ok else "FAIL"
        print(f"[{status}] {p}")
        for e in errs:
            print(f"       - {e}")
        all_ok = all_ok and ok

    print(f"\nVerified {len(targets)} diagram(s): {'ALL PASSED' if all_ok else 'FAILED'}.")
    return 0 if all_ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
