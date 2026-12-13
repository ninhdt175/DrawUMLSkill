# -*- coding: utf-8 -*-
"""
DrawUMLSkill — Visual Paradigm UML & ERD Pillow Rendering Engine.

Strict 3-color Visual Paradigm palette:
  - Canvas / System Boundary / Package body / Fragment body : #FFFFFF
  - All UML shapes, icons, activation bars, tabs, 3D nodes  : #7ACFF5
  - Lines, borders, arrowheads, text                        : #000000

Cross-platform Java logical font "Dialog" mapping:
  - Windows : Arial (arial.ttf / arialbd.ttf)
  - macOS   : Arial (Arial.ttf / Arial Bold.ttf)
  - Linux   : Liberation Sans / DejaVu Sans / Noto Sans
  - Override: UML_FONT_REG and UML_FONT_BOLD environment variables
"""

import math
import os
import time
from typing import Callable, Dict, Iterable, List, Optional, Sequence, Tuple
from PIL import Image, ImageDraw, ImageFont

WHITE = "#FFFFFF"
VP_BLUE = "#7ACFF5"
BLACK = "#000000"

_REG_FONT_CANDIDATES = [
    "C:/Windows/Fonts/arial.ttf",
    "C:/Windows/Fonts/segoeui.ttf",
    "/System/Library/Fonts/Supplemental/Arial.ttf",
    "/Library/Fonts/Arial.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
    "/usr/share/fonts/truetype/liberation2/LiberationSans-Regular.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    "/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf",
    "/usr/share/fonts/TTF/DejaVuSans.ttf",
]

_BOLD_FONT_CANDIDATES = [
    "C:/Windows/Fonts/arialbd.ttf",
    "C:/Windows/Fonts/segoeuib.ttf",
    "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
    "/Library/Fonts/Arial Bold.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
    "/usr/share/fonts/truetype/liberation2/LiberationSans-Bold.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf",
    "/usr/share/fonts/TTF/DejaVuSans-Bold.ttf",
]


def _resolve_font(env_var: str, candidates: Sequence[str]) -> str:
    override = os.environ.get(env_var)
    if override and os.path.isfile(override):
        return override
    for path in candidates:
        if os.path.isfile(path):
            return path
    raise FileNotFoundError(
        f"No Unicode sans-serif TrueType font found. Set {env_var} to a valid .ttf path."
    )


FONT_REG_PATH = _resolve_font("UML_FONT_REG", _REG_FONT_CANDIDATES)
FONT_BOLD_PATH = _resolve_font("UML_FONT_BOLD", _BOLD_FONT_CANDIDATES)


def f_reg(size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(FONT_REG_PATH, max(10, round(size * 0.90)))


def f_bold(size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(FONT_BOLD_PATH, max(10, round(size * 0.90)))


def save_png(img: Image.Image, out_path: str) -> str:
    parent = os.path.dirname(os.path.abspath(out_path))
    if parent:
        os.makedirs(parent, exist_ok=True)
    for attempt in range(5):
        try:
            img.save(out_path, format="PNG")
            return out_path
        except OSError:
            if attempt == 4:
                raise
            time.sleep(0.25)
    return out_path


# =====================================================================
# TEXT & VECTOR PRIMITIVES
# =====================================================================
def text_size(draw: ImageDraw.ImageDraw, text: str, font: ImageFont.FreeTypeFont) -> Tuple[float, float]:
    b = draw.textbbox((0, 0), text, font=font)
    return b[2] - b[0], b[3] - b[1]


def wrap_text(draw: ImageDraw.ImageDraw, text: str, font: ImageFont.FreeTypeFont, max_w: float) -> List[str]:
    lines: List[str] = []
    for para in text.split("\n"):
        words = para.split(" ")
        cur = ""
        for w in words:
            cand = f"{cur} {w}".strip() if cur else w
            if draw.textlength(cand, font=font) <= max_w or not cur:
                cur = cand
            else:
                lines.append(cur)
                cur = w
        if cur:
            lines.append(cur)
    return lines or [""]


def draw_centered_text(draw, cx, cy, text, font, fill=BLACK):
    b = draw.textbbox((0, 0), text, font=font)
    draw.text((cx - (b[2] - b[0]) / 2 - b[0], cy - (b[3] - b[1]) / 2 - b[1]), text, font=font, fill=fill)


def draw_left_text(draw, x, cy, text, font, fill=BLACK):
    b = draw.textbbox((0, 0), text, font=font)
    draw.text((x - b[0], cy - (b[3] - b[1]) / 2 - b[1]), text, font=font, fill=fill)


def draw_right_text(draw, x_right, cy, text, font, fill=BLACK):
    b = draw.textbbox((0, 0), text, font=font)
    draw.text((x_right - (b[2] - b[0]) - b[0], cy - (b[3] - b[1]) / 2 - b[1]), text, font=font, fill=fill)


def draw_multiline_centered(draw, cx, cy, lines, font, line_gap=4, fill=BLACK):
    bboxes = [draw.textbbox((0, 0), ln, font=font) for ln in lines]
    hs = [b[3] - b[1] for b in bboxes]
    y = cy - (sum(hs) + line_gap * (len(lines) - 1)) / 2
    for ln, b, h in zip(lines, bboxes, hs):
        draw.text((cx - (b[2] - b[0]) / 2 - b[0], y - b[1]), ln, font=font, fill=fill)
        y += h + line_gap


def draw_dashed_segment(draw, p1, p2, dash=10, gap=7, width=2, fill=BLACK):
    x1, y1 = p1
    x2, y2 = p2
    dx, dy = x2 - x1, y2 - y1
    dist = math.hypot(dx, dy)
    if dist < 1e-6:
        return
    ux, uy = dx / dist, dy / dist
    cur = 0.0
    while cur < dist:
        end = min(cur + dash, dist)
        draw.line([(x1 + ux * cur, y1 + uy * cur), (x1 + ux * end, y1 + uy * end)], fill=fill, width=width)
        cur += dash + gap


def draw_polyline(draw, pts, dashed=False, width=2, fill=BLACK):
    for a, b in zip(pts[:-1], pts[1:]):
        if dashed:
            draw_dashed_segment(draw, a, b, width=width, fill=fill)
        else:
            draw.line([a, b], fill=fill, width=width)


def draw_open_arrow(draw, p_from, p_to, size=14, angle_deg=28, width=2, fill=BLACK):
    ang = math.atan2(p_to[1] - p_from[1], p_to[0] - p_from[0])
    rad = math.radians(angle_deg)
    left = (p_to[0] - size * math.cos(ang - rad), p_to[1] - size * math.sin(ang - rad))
    right = (p_to[0] - size * math.cos(ang + rad), p_to[1] - size * math.sin(ang + rad))
    draw.line([left, p_to, right], fill=fill, width=width)


def draw_filled_arrow(draw, p_from, p_to, size=14, angle_deg=24, fill=BLACK):
    ang = math.atan2(p_to[1] - p_from[1], p_to[0] - p_from[0])
    rad = math.radians(angle_deg)
    left = (p_to[0] - size * math.cos(ang - rad), p_to[1] - size * math.sin(ang - rad))
    right = (p_to[0] - size * math.cos(ang + rad), p_to[1] - size * math.sin(ang + rad))
    draw.polygon([p_to, left, right], fill=fill, outline=fill)


def draw_hollow_triangle(draw, p_from, p_to, size=15, half_w=9, width=2):
    ang = math.atan2(p_to[1] - p_from[1], p_to[0] - p_from[0])
    ux, uy = math.cos(ang), math.sin(ang)
    px, py = -uy, ux
    bx, by = p_to[0] - ux * size, p_to[1] - uy * size
    pl = (bx + px * half_w, by + py * half_w)
    pr = (bx - px * half_w, by - py * half_w)
    draw.polygon([p_to, pl, pr], fill=WHITE, outline=BLACK)
    draw.line([p_to, pl, pr, p_to], fill=BLACK, width=width)


def draw_composition_diamond(draw, p_owner, p_toward, length=34, half_w=7):
    ang = math.atan2(p_toward[1] - p_owner[1], p_toward[0] - p_owner[0])
    ux, uy = math.cos(ang), math.sin(ang)
    px, py = -uy, ux
    mid = (p_owner[0] + ux * (length / 2), p_owner[1] + uy * (length / 2))
    tip = (p_owner[0] + ux * length, p_owner[1] + uy * length)
    pl = (mid[0] + px * half_w, mid[1] + py * half_w)
    pr = (mid[0] - px * half_w, mid[1] - py * half_w)
    draw.polygon([p_owner, pl, tip, pr], fill=BLACK, outline=BLACK)


def draw_aggregation_diamond(draw, p_owner, p_toward, length=34, half_w=7, width=2):
    ang = math.atan2(p_toward[1] - p_owner[1], p_toward[0] - p_owner[0])
    ux, uy = math.cos(ang), math.sin(ang)
    px, py = -uy, ux
    mid = (p_owner[0] + ux * (length / 2), p_owner[1] + uy * (length / 2))
    tip = (p_owner[0] + ux * length, p_owner[1] + uy * length)
    pl = (mid[0] + px * half_w, mid[1] + py * half_w)
    pr = (mid[0] - px * half_w, mid[1] - py * half_w)
    draw.polygon([p_owner, pl, tip, pr], fill=WHITE, outline=BLACK)
    draw.line([p_owner, pl, tip, pr, p_owner], fill=BLACK, width=width)


# =====================================================================
# VISUAL PARADIGM UML SHAPES & BCE ICONS
# =====================================================================
def draw_actor(draw, cx, top_y, scale=1.0, label="", font=None, label_gap=10):
    r = 14 * scale
    head_cy = top_y + r
    draw.ellipse([cx - r, head_cy - r, cx + r, head_cy + r], fill=VP_BLUE, outline=BLACK, width=2)
    neck_y = head_cy + r
    torso_bot = neck_y + 30 * scale
    arm_y = neck_y + 10 * scale
    arm_hw = 20 * scale
    leg_hw = 16 * scale
    leg_bot = torso_bot + 26 * scale
    draw.line([(cx, neck_y), (cx, torso_bot)], fill=BLACK, width=2)
    draw.line([(cx - arm_hw, arm_y), (cx + arm_hw, arm_y)], fill=BLACK, width=2)
    draw.line([(cx, torso_bot), (cx - leg_hw, leg_bot)], fill=BLACK, width=2)
    draw.line([(cx, torso_bot), (cx + leg_hw, leg_bot)], fill=BLACK, width=2)
    if label:
        ft = font or f_reg(20)
        lines = label.split("\n")
        draw_multiline_centered(draw, cx, leg_bot + label_gap + 10 * len(lines), lines, ft)
    return {
        "cx": cx,
        "cy": (top_y + leg_bot) / 2,
        "top": top_y,
        "bottom": leg_bot,
        "left": cx - arm_hw,
        "right": cx + arm_hw,
    }


def draw_boundary_icon(draw, cx, cy, r=19, label="", font=None):
    """Visual Paradigm Boundary icon: vertical bar + elongated stem (2.7*r) + blue circle."""
    bar_len = 2.0 * r
    conn = 2.7 * r
    total_w = conn + 2 * r
    bar_x = cx - total_w / 2
    circ_cx = bar_x + conn + r
    draw.line([(bar_x, cy - bar_len / 2), (bar_x, cy + bar_len / 2)], fill=BLACK, width=2)
    draw.line([(bar_x, cy), (circ_cx - r, cy)], fill=BLACK, width=2)
    draw.ellipse([circ_cx - r, cy - r, circ_cx + r, cy + r], fill=VP_BLUE, outline=BLACK, width=2)
    if label:
        draw_centered_text(draw, cx, cy + r + 16, label, font or f_reg(17))
    return {
        "cx": cx,
        "cy": cy,
        "left": bar_x - 4,
        "right": circ_cx + r + 4,
        "top": cy - r - 4,
        "bottom": cy + r + 28,
    }


def draw_control_icon(draw, cx, cy, r=19, label="", font=None):
    """Visual Paradigm Control icon: blue circle + top-left arrowhead (used for Controller & DAO)."""
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=VP_BLUE, outline=BLACK, width=2)
    top_x, top_y = cx, cy - r
    draw.line([(top_x + 7, top_y - 6), (top_x - 2, top_y), (top_x + 7, top_y + 6)], fill=BLACK, width=2)
    if label:
        draw_centered_text(draw, cx, cy + r + 16, label, font or f_reg(17))
    return {
        "cx": cx,
        "cy": cy,
        "left": cx - r - 4,
        "right": cx + r + 4,
        "top": cy - r - 8,
        "bottom": cy + r + 28,
    }


def draw_entity_icon(draw, cx, cy, r=19, label="", font=None):
    """Visual Paradigm Entity / DB icon: blue circle tangent to horizontal base line."""
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=VP_BLUE, outline=BLACK, width=2)
    base_hw = 1.25 * r
    draw.line([(cx - base_hw, cy + r), (cx + base_hw, cy + r)], fill=BLACK, width=2)
    if label:
        draw_centered_text(draw, cx, cy + r + 16, label, font or f_reg(17))
    return {
        "cx": cx,
        "cy": cy,
        "left": cx - base_hw - 4,
        "right": cx + base_hw + 4,
        "top": cy - r - 4,
        "bottom": cy + r + 28,
    }


def draw_rounded_node(draw, x, y, w, h, label, radius=16, font=None):
    """Rounded Activity / State node (#7ACFF5 fill, #000000 border, regular font)."""
    draw.rounded_rectangle([x, y, x + w, y + h], radius=radius, fill=VP_BLUE, outline=BLACK, width=2)
    ft = font or f_reg(18)
    lines = wrap_text(draw, label, ft, w - 20)
    draw_multiline_centered(draw, x + w / 2, y + h / 2, lines, ft, line_gap=4)
    return {
        "x": x, "y": y, "w": w, "h": h,
        "left": x, "right": x + w, "top": y, "bottom": y + h,
        "cx": x + w / 2, "cy": y + h / 2,
    }


def draw_decision_diamond(draw, cx, cy, rx=34, ry=24, label="", font=None):
    pts = [(cx, cy - ry), (cx + rx, cy), (cx, cy + ry), (cx - rx, cy)]
    draw.polygon(pts, fill=VP_BLUE, outline=BLACK)
    draw.line(pts + [pts[0]], fill=BLACK, width=2)
    if label:
        draw_centered_text(draw, cx, cy, label, font or f_reg(16))
    return {"cx": cx, "cy": cy, "left": cx - rx, "right": cx + rx, "top": cy - ry, "bottom": cy + ry}


def draw_component_box(draw, x, y, w, h, name, stereotype="<<component>>", font_st=None, font_name=None):
    """Visual Paradigm <<component>> box with top-right component glyph."""
    draw.rectangle([x, y, x + w, y + h], fill=VP_BLUE, outline=BLACK, width=2)
    # Component glyph at top-right
    gx, gy, gw, gh = x + w - 28, y + 10, 18, 22
    draw.rectangle([gx, gy, gx + gw, gy + gh], fill=WHITE, outline=BLACK, width=1)
    draw.rectangle([gx - 5, gy + 4, gx + 4, gy + 9], fill=WHITE, outline=BLACK, width=1)
    draw.rectangle([gx - 5, gy + 13, gx + 4, gy + 18], fill=WHITE, outline=BLACK, width=1)
    if stereotype:
        draw_centered_text(draw, x + w / 2, y + h * 0.34, stereotype, font_st or f_reg(15))
        draw_centered_text(draw, x + w / 2, y + h * 0.66, name, font_name or f_bold(18))
    else:
        draw_centered_text(draw, x + w / 2, y + h / 2, name, font_name or f_bold(18))
    return {
        "x": x, "y": y, "w": w, "h": h,
        "left": x, "right": x + w, "top": y, "bottom": y + h,
        "cx": x + w / 2, "cy": y + h / 2,
    }


def draw_class_box(draw, x, y, min_w, name, attrs, methods=None,
                   font_name=None, font_item=None, pad_x=10, pad_y=6, line_h=20):
    fn = font_name or f_bold(18)
    fi = font_item or f_reg(15)
    max_tw = text_size(draw, name, fn)[0] + pad_x * 2 + 12
    for a in attrs:
        max_tw = max(max_tw, text_size(draw, a, fi)[0] + pad_x * 2 + 4)
    if methods is not None:
        for m in methods:
            max_tw = max(max_tw, text_size(draw, m, fi)[0] + pad_x * 2 + 4)
    w = max(min_w, int(math.ceil(max_tw)))

    _, nh = text_size(draw, name, fn)
    header_h = nh + pad_y * 2
    attr_h = max(line_h, len(attrs) * line_h) + pad_y * 2
    meth_h = (max(line_h, len(methods) * line_h) + pad_y * 2) if methods is not None else 0
    total_h = header_h + attr_h + meth_h

    draw.rectangle([x, y, x + w, y + total_h], fill=VP_BLUE, outline=BLACK, width=2)
    draw_centered_text(draw, x + w / 2, y + header_h / 2, name, fn)

    y_div1 = y + header_h
    draw.line([(x, y_div1), (x + w, y_div1)], fill=BLACK, width=2)
    cy = y_div1 + pad_y + line_h / 2
    for a in attrs:
        draw_left_text(draw, x + pad_x, cy, a, fi)
        cy += line_h

    if methods is not None:
        y_div2 = y_div1 + attr_h
        draw.line([(x, y_div2), (x + w, y_div2)], fill=BLACK, width=2)
        cy = y_div2 + pad_y + line_h / 2
        for m in methods:
            draw_left_text(draw, x + pad_x, cy, m, fi)
            cy += line_h

    return {
        "x": x, "y": y, "w": w, "h": total_h,
        "left": x, "right": x + w, "top": y, "bottom": y + total_h,
        "cx": x + w / 2, "cy": y + total_h / 2,
    }


def draw_erd_table(draw, x, y, w, title, cols, font_title=None, font_col=None, font_badge=None,
                   pad_x=10, pad_y=8, line_h=24):
    ft = font_title or f_bold(19)
    fc = font_col or f_reg(15)
    fb = font_badge or f_bold(12)
    _, th = text_size(draw, title, ft)
    header_h = th + pad_y * 2
    body_h = len(cols) * line_h + pad_y * 2
    total_h = header_h + body_h

    draw.rectangle([x, y, x + w, y + total_h], fill=VP_BLUE, outline=BLACK, width=2)
    draw_centered_text(draw, x + w / 2, y + header_h / 2, title, ft)
    draw.line([(x, y + header_h), (x + w, y + header_h)], fill=BLACK, width=2)

    badge_w, badge_h = 26, 16
    cy = y + header_h + pad_y + line_h / 2
    for keys, col_name, dtype in cols:
        bx = x + pad_x
        if "PK" in keys:
            draw.rectangle([bx, cy - badge_h / 2, bx + badge_w, cy + badge_h / 2], fill=WHITE, outline=BLACK, width=1)
            draw_centered_text(draw, bx + badge_w / 2, cy, "PK", fb)
        if "FK" in keys:
            fx = bx + (badge_w + 4 if "PK" in keys else 0)
            draw.rectangle([fx, cy - badge_h / 2, fx + badge_w, cy + badge_h / 2], fill=WHITE, outline=BLACK, width=1)
            draw_centered_text(draw, fx + badge_w / 2, cy, "FK", fb)
        name_x = x + pad_x + (badge_w * 2 + 12)
        draw_left_text(draw, name_x, cy, col_name, fc)
        draw_right_text(draw, x + w - pad_x, cy, dtype, fc)
        cy += line_h

    return {
        "x": x, "y": y, "w": w, "h": total_h,
        "left": x, "right": x + w, "top": y, "bottom": y + total_h,
        "cx": x + w / 2, "cy": y + total_h / 2,
    }


def _auto_connect_boxes(b1: dict, b2: dict):
    if not (b1["bottom"] < b2["top"] - 10 or b2["bottom"] < b1["top"] - 10):
        cy = (max(b1["top"], b2["top"]) + min(b1["bottom"], b2["bottom"])) / 2
        if b1["cx"] < b2["cx"]:
            return [(b1["right"], cy), (b2["left"], cy)]
        return [(b1["left"], cy), (b2["right"], cy)]
    cx = (max(b1["left"], b2["left"]) + min(b1["right"], b2["right"])) / 2
    if b1["cy"] < b2["cy"]:
        return [(cx, b1["bottom"]), (cx, b2["top"])]
    return [(cx, b1["top"]), (cx, b2["bottom"])]


# =====================================================================
# RENDERER 1: USE CASE DIAGRAM (with Actor Generalization & Extension Points)
# =====================================================================
def render_usecase(spec: dict, out_path: str) -> str:
    """
    spec:
      width, height, system_name,
      parent_actor: "Người dùng",
      child_actors: [("nv", "Nhân viên"), ("kh", "Khách hàng")],  # may be empty
      usecases: {key: (cx, cy, rx, ry, label[, ext_points_list])},
      actor_links: [(actor_key, uc_key[, route_pts])],
      rel_links: [(src_uc, dst_uc, "<<include>>" or "<<extend>>", lx_off, ly_off)]
    """
    W = spec.get("width", 1600)
    H = spec.get("height", 800)
    img = Image.new("RGB", (W, H), WHITE)
    draw = ImageDraw.Draw(img)

    sb_x1, sb_y1, sb_x2, sb_y2 = 290, 25, W - 30, H - 25
    draw.rectangle([sb_x1, sb_y1, sb_x2, sb_y2], fill=WHITE, outline=BLACK, width=2)
    draw_centered_text(draw, (sb_x1 + sb_x2) / 2, sb_y1 + 28, spec["system_name"], f_bold(24))

    actors = {}
    children = spec.get("child_actors", [])
    if children:
        y_positions = [95] + [95 + int((H - 280) * (i + 1) / len(children)) for i in range(len(children))]
    else:
        y_positions = [H // 2 - 45]

    a_parent = draw_actor(draw, 145, y_positions[0], scale=1.05, label=spec["parent_actor"], font=f_reg(20))
    actors["parent"] = a_parent

    for idx, (akey, alabel) in enumerate(children):
        a_ch = draw_actor(draw, 145, y_positions[idx + 1], scale=1.05, label=alabel, font=f_reg(20))
        actors[akey] = a_ch
        if idx == 0:
            p = [(a_ch["cx"], a_ch["top"] - 8), (a_parent["cx"], a_parent["bottom"] + 34)]
            draw.line(p, fill=BLACK, width=2)
            draw_hollow_triangle(draw, p[0], p[1], size=15, half_w=9)
        else:
            ch_x = 42 + (idx - 1) * 18
            p = [
                (a_ch["left"] - 8, a_ch["cy"]),
                (ch_x, a_ch["cy"]),
                (ch_x, a_parent["cy"] + (idx - 1) * 10),
                (a_parent["left"] - 8, a_parent["cy"] + (idx - 1) * 10),
            ]
            draw_polyline(draw, p)
            draw_hollow_triangle(draw, p[-2], p[-1], size=15, half_w=9)

    ucs = spec["usecases"]
    auto_ext: Dict[str, List[str]] = {}
    for src, dst, rel_label, *_ in spec.get("rel_links", []):
        if "extend" in rel_label.lower():
            src_lbl = ucs[src][4].replace("\n", " ")
            auto_ext.setdefault(dst, []).append(src_lbl)

    def get_uc_geom(key):
        item = ucs[key]
        cx, cy, rx, ry, lbl = item[:5]
        ext_pts = item[5] if len(item) > 5 else auto_ext.get(key, [])
        if ext_pts:
            rx = max(rx, 205)
            ry = max(ry, 68 + 18 * max(0, len(ext_pts) - 1))
        return cx, cy, rx, ry, lbl, ext_pts

    def edge_pt(key, tx, ty):
        cx, cy, rx, ry, _, _ = get_uc_geom(key)
        ang = math.atan2(ty - cy, tx - cx)
        return (cx + rx * math.cos(ang), cy + ry * math.sin(ang))

    for key in ucs:
        cx, cy, rx, ry, lbl, ext_pts = get_uc_geom(key)
        draw.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=VP_BLUE, outline=BLACK, width=2)
        if ext_pts:
            div_y = cy - ry * 0.12
            half_chord = rx * math.sqrt(max(0.0, 1.0 - ((div_y - cy) / ry) ** 2))
            draw.line([(cx - half_chord, div_y), (cx + half_chord, div_y)], fill=BLACK, width=2)
            draw_multiline_centered(draw, cx, (cy - ry + div_y) / 2 + 2, lbl.split("\n"), f_reg(19), line_gap=3)
            draw_centered_text(draw, cx, div_y + 18, "extension points", f_bold(17))
            for i, ep in enumerate(ext_pts):
                draw_centered_text(draw, cx, div_y + 40 + i * 20, ep, f_reg(17))
        else:
            draw_multiline_centered(draw, cx, cy, lbl.split("\n"), f_reg(20), line_gap=4)

    for link in spec.get("actor_links", []):
        akey, ukey = link[0], link[1]
        route = link[2] if len(link) > 2 else None
        ac = actors[akey]
        ucx, ucy, urx, ury, _, _ = get_uc_geom(ukey)
        if route:
            pts = [(ac["right"] + 10, ac["cy"] + route[0])] + route[1:] + [(ucx - urx, ucy)]
            draw_polyline(draw, pts)
        else:
            draw.line([(ac["right"] + 10, ac["cy"]), (ucx - urx, ucy)], fill=BLACK, width=2)

    ft_rel = f_reg(18)
    for src, dst, rel_label, lx_off, ly_off in spec.get("rel_links", []):
        scx, scy = get_uc_geom(src)[:2]
        dcx, dcy = get_uc_geom(dst)[:2]
        p1 = edge_pt(src, dcx, dcy)
        p2 = edge_pt(dst, scx, scy)
        draw_dashed_segment(draw, p1, p2, width=2)
        draw_open_arrow(draw, p1, p2, size=14)
        mx, my = (p1[0] + p2[0]) / 2 + lx_off, (p1[1] + p2[1]) / 2 + ly_off
        tw, th = text_size(draw, rel_label, ft_rel)
        draw.rectangle([mx - tw / 2 - 4, my - th / 2 - 2, mx + tw / 2 + 4, my + th / 2 + 2], fill=WHITE)
        draw_centered_text(draw, mx, my, rel_label, ft_rel)

    return save_png(img, out_path)


# =====================================================================
# RENDERER 2: ANALYSIS / DESIGN CLASS DIAGRAM (2 or 3 compartments)
# =====================================================================
def render_class_diagram(spec: dict, out_path: str, design_mode: bool = False,
                         show_methods: Optional[bool] = None) -> str:
    """
    spec:
      width, height,
      classes: {key: (x, y, min_w, name, attrs[, methods])},
      rels:
        ("gen", child_key, parent_key, pts_or_none)
        ("assoc", k1, k2, m1, m2, arrow_to_k2_bool, pts_or_none, m1_off, m2_off)
        ("comp", owner_key, part_key, m_own, m_part, pts_or_none, m1_off, m2_off)
        ("agg", owner_key, part_key, m_own, m_part, pts_or_none, m1_off, m2_off)
        ("dep", src_key, dst_key, pts_or_none)
    """
    W = spec["width"]
    H = spec["height"]
    img = Image.new("RGB", (W, H), WHITE)
    draw = ImageDraw.Draw(img)

    fn = f_bold(16 if design_mode else 20)
    fi = f_reg(13 if design_mode else 17)
    fm = f_bold(15 if design_mode else 18)
    line_h = 18 if design_mode else 23
    pad_x = 8 if design_mode else 10
    pad_y = 5 if design_mode else 7
    include_methods = design_mode if show_methods is None else show_methods

    boxes = {}
    for key, item in spec["classes"].items():
        x, y, min_w, name, attrs = item[:5]
        methods = item[5] if (include_methods and len(item) > 5) else None
        boxes[key] = draw_class_box(
            draw, x, y, min_w, name, attrs, methods=methods,
            font_name=fn, font_item=fi, pad_x=pad_x, pad_y=pad_y, line_h=line_h,
        )

    def resolve_pts(b1, b2, spec_pts):
        if spec_pts is None:
            return _auto_connect_boxes(b1, b2)
        return spec_pts(b1, b2) if callable(spec_pts) else spec_pts

    for rel in spec.get("rels", []):
        kind = rel[0]
        if kind == "gen":
            _, ck, pk, sp = rel
            pts = resolve_pts(boxes[ck], boxes[pk], sp)
            draw_polyline(draw, pts)
            draw_hollow_triangle(draw, pts[-2], pts[-1], size=14, half_w=8)
        elif kind == "dep":
            _, sk, dk, sp = rel
            pts = resolve_pts(boxes[sk], boxes[dk], sp)
            draw_polyline(draw, pts, dashed=True)
            draw_open_arrow(draw, pts[-2], pts[-1], size=12)
        elif kind == "assoc":
            _, k1, k2, m1, m2, arrow, sp, off1, off2 = rel
            pts = resolve_pts(boxes[k1], boxes[k2], sp)
            draw_polyline(draw, pts)
            if arrow:
                draw_open_arrow(draw, pts[-2], pts[-1], size=12)
            if m1:
                draw_centered_text(draw, pts[0][0] + off1[0], pts[0][1] + off1[1], m1, fm)
            if m2:
                draw_centered_text(draw, pts[-1][0] + off2[0], pts[-1][1] + off2[1], m2, fm)
        elif kind == "comp":
            _, k1, k2, m1, m2, sp, off1, off2 = rel
            pts = resolve_pts(boxes[k1], boxes[k2], sp)
            draw_polyline(draw, pts)
            draw_composition_diamond(draw, pts[0], pts[1], length=34, half_w=7)
            if m1:
                draw_centered_text(draw, pts[0][0] + off1[0], pts[0][1] + off1[1], m1, fm)
            if m2:
                draw_centered_text(draw, pts[-1][0] + off2[0], pts[-1][1] + off2[1], m2, fm)
        elif kind == "agg":
            _, k1, k2, m1, m2, sp, off1, off2 = rel
            pts = resolve_pts(boxes[k1], boxes[k2], sp)
            draw_polyline(draw, pts)
            draw_aggregation_diamond(draw, pts[0], pts[1], length=34, half_w=7)
            if m1:
                draw_centered_text(draw, pts[0][0] + off1[0], pts[0][1] + off1[1], m1, fm)
            if m2:
                draw_centered_text(draw, pts[-1][0] + off2[0], pts[-1][1] + off2[1], m2, fm)

    return save_png(img, out_path)


# =====================================================================
# RENDERER 3: SEQUENCE DIAGRAM (100% non-bold regular font, flat 1..N)
# =====================================================================
def render_sequence(spec: dict, out_path: str) -> str:
    """
    spec:
      width, height, header_cy, bottom_y,
      lifelines: [(kind, x, label)], kind in ("actor", "boundary", "control", "entity")
      frames: [(x1, y1, x2, y2, tag, guard, divider_y, guard2, guard_x)],
      activations: [(label, y1, y2)],
      messages: [(from_lbl, to_lbl, y, text, is_return, text_cx_or_none)]
    """
    W = spec.get("width", 1740)
    H = spec.get("height", 960)
    header_cy = spec.get("header_cy", 56)
    bottom_y = spec.get("bottom_y", H - 26)
    img = Image.new("RGB", (W, H), WHITE)
    draw = ImageDraw.Draw(img)

    n_life = len(spec["lifelines"])
    ft_life = f_reg(15 if n_life >= 8 else 16)
    ft_msg = f_reg(14 if n_life >= 8 else 15)
    hw = 7

    for fr in spec.get("frames", []):
        x1, y1, x2, y2, tag, guard, div_y, guard2, gx = fr
        draw.rectangle([x1, y1, x2, y2], fill=WHITE, outline=BLACK, width=2)
        tw = max(62, int(text_size(draw, tag, ft_msg)[0] + 26))
        th = 28
        pent = [(x1, y1), (x1 + tw, y1), (x1 + tw, y1 + th - 9), (x1 + tw - 9, y1 + th), (x1, y1 + th)]
        draw.polygon(pent, fill=VP_BLUE, outline=BLACK)
        draw.line(pent + [pent[0]], fill=BLACK, width=2)
        draw_centered_text(draw, x1 + (tw - 6) / 2, y1 + th / 2, tag, ft_msg)
        if guard:
            gw, gh = text_size(draw, guard, ft_msg)
            gx_actual = gx if gx is not None else (x1 + tw + 10)
            gy = y1 + th / 2
            draw.rectangle([gx_actual - 4, gy - gh / 2 - 2, gx_actual + gw + 4, gy + gh / 2 + 2], fill=WHITE)
            draw_left_text(draw, gx_actual, gy, guard, ft_msg)
        if div_y is not None:
            draw_dashed_segment(draw, (x1, div_y), (x2, div_y), dash=8, gap=6, width=2)
            if guard2:
                gw2, gh2 = text_size(draw, guard2, ft_msg)
                gx2 = gx if gx is not None else (x1 + 12)
                gy2 = div_y + 16
                draw.rectangle([gx2 - 4, gy2 - gh2 / 2 - 2, gx2 + gw2 + 4, gy2 + gh2 / 2 + 2], fill=WHITE)
                draw_left_text(draw, gx2, gy2, guard2, ft_msg)

    xs = {}
    for kind, x, label in spec["lifelines"]:
        xs[label] = x
        if kind == "actor":
            draw_actor(draw, x, header_cy - 34, scale=0.82, label="", font=ft_life)
            draw_multiline_centered(draw, x, header_cy + 54, label.split("\n"), ft_life, line_gap=3)
            line_top = header_cy + 80
        elif kind == "boundary":
            draw_boundary_icon(draw, x, header_cy, r=19, label="", font=ft_life)
            draw_centered_text(draw, x, header_cy + 36, label, ft_life)
            line_top = header_cy + 56
        elif kind == "control":
            draw_control_icon(draw, x, header_cy, r=19, label="", font=ft_life)
            draw_centered_text(draw, x, header_cy + 36, label, ft_life)
            line_top = header_cy + 56
        elif kind == "entity":
            draw_entity_icon(draw, x, header_cy, r=19, label="", font=ft_life)
            draw_centered_text(draw, x, header_cy + 36, label, ft_life)
            line_top = header_cy + 56
        else:
            raise ValueError(f"Unknown lifeline kind: {kind}")
        draw_dashed_segment(draw, (x, line_top), (x, bottom_y), dash=8, gap=6, width=2)

    for lbl, y1, y2 in spec.get("activations", []):
        cx = xs[lbl]
        draw.rectangle([cx - hw, y1, cx + hw, y2], fill=VP_BLUE, outline=BLACK, width=2)

    for frm, to, y, text, is_ret, text_cx in spec["messages"]:
        x1, x2 = xs[frm], xs[to]
        sx, ex = (x1 + hw, x2 - hw) if x2 > x1 else (x1 - hw, x2 + hw)
        if is_ret:
            draw_dashed_segment(draw, (sx, y), (ex, y), dash=8, gap=6, width=2)
            draw_open_arrow(draw, (sx, y), (ex, y), size=12)
        else:
            draw.line([(sx, y), (ex, y)], fill=BLACK, width=2)
            draw_filled_arrow(draw, (sx, y), (ex, y), size=12)
        cx = text_cx if text_cx is not None else (sx + ex) / 2
        cy = y - 14
        tw, th = text_size(draw, text, ft_msg)
        draw.rectangle([cx - tw / 2 - 4, cy - th / 2 - 2, cx + tw / 2 + 4, cy + th / 2 + 2], fill=WHITE)
        draw_centered_text(draw, cx, cy, text, ft_msg)

    return save_png(img, out_path)


# =====================================================================
# RENDERER 4: ERD / RELATIONAL DATABASE DIAGRAM
# =====================================================================
def render_erd(spec: dict, out_path: str) -> str:
    W, H = spec["width"], spec["height"]
    img = Image.new("RGB", (W, H), WHITE)
    draw = ImageDraw.Draw(img)

    ft, fc, fm = f_bold(19), f_reg(15), f_bold(17)
    tables = {}
    for key, (x, y, w, title, cols) in spec["tables"].items():
        tables[key] = draw_erd_table(draw, x, y, w, title, cols, font_title=ft, font_col=fc, line_h=24)

    for k1, k2, m1, m2, sp, off1, off2 in spec.get("rels", []):
        t1, t2 = tables[k1], tables[k2]
        pts = (sp(t1, t2) if callable(sp) else sp) if sp is not None else _auto_connect_boxes(t1, t2)
        draw_polyline(draw, pts)
        if m1:
            draw_centered_text(draw, pts[0][0] + off1[0], pts[0][1] + off1[1], m1, fm)
        if m2:
            draw_centered_text(draw, pts[-1][0] + off2[0], pts[-1][1] + off2[1], m2, fm)

    return save_png(img, out_path)


# =====================================================================
# RENDERER 5: PACKAGE DIAGRAM (4-layer MVC+DAO or custom N packages)
# =====================================================================
def _draw_pkg_container(draw, x, y, w, h, name, tab_w=170, font_tab=None):
    tab_h = 38
    ft = font_tab or f_bold(22)
    tw = max(tab_w, int(text_size(draw, name, ft)[0] + 32))
    draw.rectangle([x, y, x + tw, y + tab_h], fill=VP_BLUE, outline=BLACK, width=2)
    draw_centered_text(draw, x + tw / 2, y + tab_h / 2, name, ft)
    draw.rectangle([x, y + tab_h, x + w, y + h], fill=WHITE, outline=BLACK, width=2)
    return {
        "x": x, "y": y, "w": w, "h": h,
        "left": x, "right": x + w, "top": y + tab_h, "bottom": y + h,
        "cx": x + w / 2, "cy": y + tab_h + (h - tab_h) / 2,
    }


def _draw_pkg_items(draw, pkg_rect, names, cols, rows, as_component=False):
    if not names:
        return
    inner_w = pkg_rect["w"] - 36
    inner_h = pkg_rect["bottom"] - pkg_rect["top"] - 36
    gap_x, gap_y = 14, 20
    cw = (inner_w - gap_x * (cols - 1)) / cols
    ch = min(84, (inner_h - gap_y * (rows - 1)) / rows)
    top_offset = pkg_rect["top"] + (pkg_rect["bottom"] - pkg_rect["top"] - (ch * rows + gap_y * (rows - 1))) / 2
    for idx, cname in enumerate(names):
        r, c = idx // cols, idx % cols
        bx = pkg_rect["x"] + 18 + c * (cw + gap_x)
        by = top_offset + r * (ch + gap_y)
        if as_component:
            draw_component_box(draw, bx, by, cw, ch, cname, font_st=f_reg(14), font_name=f_bold(16))
        else:
            draw.rectangle([bx, by, bx + cw, by + ch], fill=VP_BLUE, outline=BLACK, width=2)
            fsize = 17
            while fsize > 12 and text_size(draw, cname, f_reg(fsize))[0] > cw - 12:
                fsize -= 1
            draw_centered_text(draw, bx + cw / 2, by + ch / 2, cname, f_reg(fsize))


def render_package(spec: dict, out_path: str) -> str:
    """
    Standard 4-package MVC+DAO layout:
      spec: view_classes, ctrl_classes, model_classes, dao_classes (lists of names)
    """
    W, H = spec.get("width", 1620), spec.get("height", 860)
    img = Image.new("RGB", (W, H), WHITE)
    draw = ImageDraw.Draw(img)
    ft_dep = f_reg(18)

    p_view = _draw_pkg_container(draw, 35, 30, 640, 330, "view", 160)
    v_cls = spec["view_classes"]
    _draw_pkg_items(draw, p_view, v_cls, 3 if len(v_cls) > 4 else 2, 2)

    p_ctrl = _draw_pkg_container(draw, 945, 30, 640, 330, "controller", 190)
    _draw_pkg_items(draw, p_ctrl, spec["ctrl_classes"], max(1, len(spec["ctrl_classes"])), 1)

    p_model = _draw_pkg_container(draw, 35, 500, 640, 330, "model", 160)
    m_cls = spec["model_classes"]
    _draw_pkg_items(draw, p_model, m_cls, 4 if len(m_cls) >= 7 else 3, 2)

    p_dao = _draw_pkg_container(draw, 945, 500, 640, 330, "dao", 160)
    d_cls = spec["dao_classes"]
    _draw_pkg_items(draw, p_dao, d_cls, 3 if len(d_cls) >= 5 else 2, 2)

    y_vc = p_view["cy"]
    draw_dashed_segment(draw, (p_view["right"], y_vc), (p_ctrl["left"], y_vc), width=2)
    draw_open_arrow(draw, (p_view["right"], y_vc), (p_ctrl["left"], y_vc), size=14)
    draw_centered_text(draw, (p_view["right"] + p_ctrl["left"]) / 2, y_vc - 22, "<<import>>", ft_dep)

    x_vm = p_view["cx"]
    draw_dashed_segment(draw, (x_vm, p_view["bottom"]), (x_vm, p_model["top"]), width=2)
    draw_open_arrow(draw, (x_vm, p_view["bottom"]), (x_vm, p_model["top"]), size=14)
    draw_left_text(draw, x_vm + 14, (p_view["bottom"] + p_model["top"]) / 2, "<<import>>", ft_dep)

    x_cd = p_ctrl["cx"]
    draw_dashed_segment(draw, (x_cd, p_ctrl["bottom"]), (x_cd, p_dao["top"]), width=2)
    draw_open_arrow(draw, (x_cd, p_ctrl["bottom"]), (x_cd, p_dao["top"]), size=14)
    draw_left_text(draw, x_cd + 14, (p_ctrl["bottom"] + p_dao["top"]) / 2, "<<import>>", ft_dep)

    y_dm = p_dao["cy"]
    draw_dashed_segment(draw, (p_dao["left"], y_dm), (p_model["right"], y_dm), width=2)
    draw_open_arrow(draw, (p_dao["left"], y_dm), (p_model["right"], y_dm), size=14)
    draw_centered_text(draw, (p_model["right"] + p_dao["left"]) / 2, y_dm - 22, "<<import>>", ft_dep)

    p_cm_s = (p_ctrl["left"], p_ctrl["bottom"] - 20)
    p_cm_e = (p_model["right"], p_model["top"] + 20)
    draw_dashed_segment(draw, p_cm_s, p_cm_e, width=2)
    draw_open_arrow(draw, p_cm_s, p_cm_e, size=14)
    draw_centered_text(draw, (p_cm_s[0] + p_cm_e[0]) / 2 - 58, (p_cm_s[1] + p_cm_e[1]) / 2 - 22, "<<import>>", ft_dep)

    return save_png(img, out_path)


def render_package_custom(spec: dict, out_path: str) -> str:
    """
    Flexible Package / Component diagram:
      spec:
        width, height,
        packages: {key: (x, y, w, h, name, items, cols, rows[, as_component_bool])},
        deps: [(src_key, dst_key, label, pts_or_none, lx_off, ly_off)]
    """
    W, H = spec.get("width", 1680), spec.get("height", 860)
    img = Image.new("RGB", (W, H), WHITE)
    draw = ImageDraw.Draw(img)
    ft_dep = f_reg(17)

    pkgs = {}
    for key, item in spec["packages"].items():
        x, y, w, h, name, items, cols, rows = item[:8]
        as_comp = item[8] if len(item) > 8 else False
        pkgs[key] = _draw_pkg_container(draw, x, y, w, h, name)
        _draw_pkg_items(draw, pkgs[key], items, cols, rows, as_component=as_comp)

    for src, dst, label, sp, lx_off, ly_off in spec.get("deps", []):
        p1, p2 = pkgs[src], pkgs[dst]
        pts = (sp(p1, p2) if callable(sp) else sp) if sp is not None else _auto_connect_boxes(p1, p2)
        draw_polyline(draw, pts, dashed=True)
        draw_open_arrow(draw, pts[-2], pts[-1], size=14)
        if label:
            mid_idx = len(pts) // 2 - 1
            mx = (pts[mid_idx][0] + pts[mid_idx + 1][0]) / 2 + lx_off
            my = (pts[mid_idx][1] + pts[mid_idx + 1][1]) / 2 + ly_off
            tw, th = text_size(draw, label, ft_dep)
            draw.rectangle([mx - tw / 2 - 4, my - th / 2 - 2, mx + tw / 2 + 4, my + th / 2 + 2], fill=WHITE)
            draw_centered_text(draw, mx, my, label, ft_dep)

    return save_png(img, out_path)


# =====================================================================
# RENDERER 6: J2EE 3-TIER DEPLOYMENT DIAGRAM (1 client or multi-client)
# =====================================================================
def render_deployment(prefix: str, out_path: str,
                      clients: Optional[List[dict]] = None,
                      server_title: str = "Máy chủ ứng dụng J2EE",
                      db_title: str = "Máy chủ cơ sở dữ liệu",
                      db_env: str = "Hệ quản trị MySQL") -> str:
    """
    Renders a 3-tier J2EE Deployment Diagram with 3D Visual Paradigm hardware nodes.
    Pass `clients=[{"title": "...", "env": "...", "artifact": "...", "proto": "..."}, ...]`
    to draw multi-branch clients (e.g., Customer Web Client + Staff Client).
    """
    multi = clients is not None and len(clients) >= 2
    W = 1700 if multi else 1660
    H = 780 if multi else 650
    img = Image.new("RGB", (W, H), WHITE)
    draw = ImageDraw.Draw(img)

    ft_st, ft_sub, ft_proto = f_reg(17), f_bold(19), f_reg(18)

    def node3d(x, y, w, h, d, st, title):
        top_poly = [(x, y), (x + d, y - d), (x + w + d, y - d), (x + w, y)]
        draw.polygon(top_poly, fill=VP_BLUE, outline=BLACK)
        draw.line(top_poly + [top_poly[0]], fill=BLACK, width=2)
        right_poly = [(x + w, y), (x + w + d, y - d), (x + w + d, y + h - d), (x + w, y + h)]
        draw.polygon(right_poly, fill=VP_BLUE, outline=BLACK)
        draw.line(right_poly + [right_poly[0]], fill=BLACK, width=2)
        draw.rectangle([x, y, x + w, y + h], fill=VP_BLUE, outline=BLACK, width=2)
        draw_centered_text(draw, x + w / 2, y + 24, st, ft_st)
        draw_centered_text(draw, x + w / 2, y + 52, title, f_bold(20))
        return {"x": x, "y": y, "w": w, "h": h, "left": x, "right": x + w + d, "cy": y + h / 2}

    def artifact(x, y, w, h, name):
        draw.rectangle([x, y, x + w, y + h], fill=VP_BLUE, outline=BLACK, width=2)
        ix, iy, iw, ih, fold = x + w - 26, y + 10, 16, 20, 6
        poly = [(ix, iy), (ix + iw - fold, iy), (ix + iw, iy + fold), (ix + iw, iy + ih), (ix, iy + ih)]
        draw.polygon(poly, fill=WHITE, outline=BLACK)
        draw.line(poly + [poly[0]], fill=BLACK, width=1)
        draw.line([(ix + iw - fold, iy), (ix + iw - fold, iy + fold), (ix + iw, iy + fold)], fill=BLACK, width=1)
        draw_centered_text(draw, x + w / 2, y + h * 0.34, "<<artifact>>", f_reg(16))
        draw_centered_text(draw, x + w / 2, y + h * 0.68, name, ft_sub)

    if multi:
        n2 = node3d(620, 95, 450, 600, 26, "<<device>>", server_title)
        n3 = node3d(1275, 130, 365, 520, 26, "<<device>>", db_title)
        client_nodes = []
        n_cl = len(clients)
        ch = int((H - 110 - 30 * (n_cl - 1)) / n_cl)
        for i, cl in enumerate(clients):
            cy_top = 60 + i * (ch + 30)
            cn = node3d(35, cy_top, 380, ch, 24, "<<device>>", cl["title"])
            ex, ey, ew, eh = cn["x"] + 22, cn["y"] + 82, cn["w"] - 44, ch - 104
            draw.rectangle([ex, ey, ex + ew, ey + eh], fill=WHITE, outline=BLACK, width=2)
            draw_centered_text(draw, ex + ew / 2, ey + 24, "<<executionEnvironment>>", f_reg(16))
            draw_centered_text(draw, ex + ew / 2, ey + 52, cl["env"], ft_sub)
            artifact(ex + 22, ey + 78, ew - 44, eh - 96, cl["artifact"])
            client_nodes.append((cn, cl.get("proto", "<<HTTP / HTTPS>>")))
    else:
        cl0 = (clients[0] if clients else {
            "title": "Máy khách",
            "env": "Trình duyệt web",
            "artifact": f"{prefix}WebUI.html",
            "proto": "<<HTTP / HTTPS>>",
        })
        n1 = node3d(35, 95, 360, 480, 26, "<<device>>", cl0["title"])
        e1 = (n1["x"] + 24, n1["y"] + 90, n1["w"] - 48, 350)
        draw.rectangle([e1[0], e1[1], e1[0] + e1[2], e1[1] + e1[3]], fill=WHITE, outline=BLACK, width=2)
        draw_centered_text(draw, e1[0] + e1[2] / 2, e1[1] + 28, "<<executionEnvironment>>", ft_st)
        draw_centered_text(draw, e1[0] + e1[2] / 2, e1[1] + 58, cl0["env"], ft_sub)
        artifact(e1[0] + 28, e1[1] + 115, e1[2] - 56, 110, cl0["artifact"])
        client_nodes = [(n1, cl0.get("proto", "<<HTTP / HTTPS>>"))]
        n2 = node3d(595, 65, 450, 540, 26, "<<device>>", server_title)
        n3 = node3d(1240, 95, 360, 480, 26, "<<device>>", db_title)

    e2_h = (n2["h"] - 140) // 2
    e2a = (n2["x"] + 26, n2["y"] + 88, n2["w"] - 52, e2_h)
    draw.rectangle([e2a[0], e2a[1], e2a[0] + e2a[2], e2a[1] + e2a[3]], fill=WHITE, outline=BLACK, width=2)
    draw_centered_text(draw, e2a[0] + e2a[2] / 2, e2a[1] + 24, "<<executionEnvironment>>", ft_st)
    draw_centered_text(draw, e2a[0] + e2a[2] / 2, e2a[1] + 52, "Web Container Servlet và JSP", ft_sub)
    artifact(e2a[0] + 36, e2a[1] + 82, e2a[2] - 72, e2_h - 104, f"{prefix}Web.war")

    e2b = (n2["x"] + 26, e2a[1] + e2a[3] + 24, n2["w"] - 52, e2_h)
    draw.rectangle([e2b[0], e2b[1], e2b[0] + e2b[2], e2b[1] + e2b[3]], fill=WHITE, outline=BLACK, width=2)
    draw_centered_text(draw, e2b[0] + e2b[2] / 2, e2b[1] + 24, "<<executionEnvironment>>", ft_st)
    draw_centered_text(draw, e2b[0] + e2b[2] / 2, e2b[1] + 52, "EJB Container nghiệp vụ", ft_sub)
    artifact(e2b[0] + 36, e2b[1] + 82, e2b[2] - 72, e2_h - 104, f"{prefix}Core.jar")

    e3 = (n3["x"] + 24, n3["y"] + 90, n3["w"] - 48, n3["h"] - 130)
    draw.rectangle([e3[0], e3[1], e3[0] + e3[2], e3[1] + e3[3]], fill=WHITE, outline=BLACK, width=2)
    draw_centered_text(draw, e3[0] + e3[2] / 2, e3[1] + 28, "<<executionEnvironment>>", ft_st)
    draw_centered_text(draw, e3[0] + e3[2] / 2, e3[1] + 58, db_env, ft_sub)
    artifact(e3[0] + 28, e3[1] + 115, e3[2] - 56, 110, f"{prefix}_DB.sql")

    for cn, proto in client_nodes:
        yl = cn["cy"]
        draw.line([(cn["right"], yl), (n2["left"], yl)], fill=BLACK, width=2)
        draw_centered_text(draw, (cn["right"] + n2["left"]) / 2, yl - 24, proto, ft_proto)

    y_db = n3["cy"]
    draw.line([(n2["right"], y_db), (n3["left"], y_db)], fill=BLACK, width=2)
    draw_centered_text(draw, (n2["right"] + n3["left"]) / 2, y_db - 24, "<<JDBC / TCP-IP>>", ft_proto)

    return save_png(img, out_path)
