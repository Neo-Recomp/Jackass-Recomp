#!/usr/bin/env python3
"""
Generates the 4x HD (1024x512) Keyboard & Mouse prompt atlas for Jackass: The Game (PC),
replacing the PlayStation button atlas (hash 8227bc9f97747175, base 256x128)
to match the layout in games/jackass-pc/keys.ini.

100% pure Python (zero external dependencies) and 100% original art (GitHub-safe).
"""

import math
import struct
import zlib
from pathlib import Path

W_BASE, H_BASE = 256, 128
SCALE = 4
W, H = W_BASE * SCALE, H_BASE * SCALE  # 1024 x 512 (4x HD)
KEY_HEX = "8227bc9f97747175"

VECTOR_FONT = {
    "A": [[(0.10, 0.96), (0.50, 0.04), (0.90, 0.96)], [(0.24, 0.66), (0.76, 0.66)]],
    "B": [
        [(0.16, 0.05), (0.16, 0.95)],
        [(0.16, 0.05), (0.62, 0.05), (0.80, 0.14), (0.84, 0.27), (0.78, 0.42), (0.62, 0.48), (0.16, 0.48)],
        [(0.62, 0.48), (0.82, 0.56), (0.88, 0.72), (0.82, 0.88), (0.64, 0.95), (0.16, 0.95)],
    ],
    "C": [[(0.86, 0.20), (0.72, 0.06), (0.48, 0.04), (0.24, 0.16), (0.14, 0.36), (0.14, 0.64), (0.24, 0.84), (0.48, 0.96), (0.72, 0.94), (0.86, 0.80)]],
    "D": [[(0.16, 0.05), (0.16, 0.95), (0.54, 0.95), (0.76, 0.85), (0.86, 0.66), (0.86, 0.34), (0.76, 0.15), (0.54, 0.05), (0.16, 0.05)]],
    "E": [[(0.84, 0.05), (0.18, 0.05), (0.18, 0.95), (0.84, 0.95)], [(0.18, 0.49), (0.74, 0.49)]],
    "F": [[(0.84, 0.05), (0.18, 0.05), (0.18, 0.95)], [(0.18, 0.49), (0.74, 0.49)]],
    "H": [[(0.18, 0.05), (0.18, 0.95)], [(0.82, 0.05), (0.82, 0.95)], [(0.18, 0.49), (0.82, 0.49)]],
    "I": [[(0.28, 0.05), (0.72, 0.05)], [(0.50, 0.05), (0.50, 0.95)], [(0.28, 0.95), (0.72, 0.95)]],
    "P": [[(0.18, 0.95), (0.18, 0.05), (0.62, 0.05), (0.80, 0.14), (0.85, 0.30), (0.80, 0.46), (0.62, 0.54), (0.18, 0.54)]],
    "Q": [
        [(0.50, 0.04), (0.26, 0.12), (0.14, 0.32), (0.14, 0.64), (0.26, 0.86), (0.50, 0.94), (0.74, 0.86), (0.86, 0.64), (0.86, 0.32), (0.74, 0.12), (0.50, 0.04)],
        [(0.58, 0.72), (0.90, 0.98)],
    ],
    "R": [
        [(0.18, 0.95), (0.18, 0.05), (0.62, 0.05), (0.80, 0.14), (0.84, 0.29), (0.78, 0.44), (0.62, 0.51), (0.18, 0.51)],
        [(0.56, 0.51), (0.86, 0.95)],
    ],
    "S": [[(0.82, 0.18), (0.68, 0.06), (0.46, 0.04), (0.24, 0.12), (0.16, 0.26), (0.24, 0.41), (0.50, 0.49), (0.76, 0.57), (0.85, 0.72), (0.76, 0.88), (0.52, 0.96), (0.28, 0.93), (0.14, 0.81)]],
    "T": [[(0.10, 0.05), (0.90, 0.05)], [(0.50, 0.05), (0.50, 0.95)]],
    "W": [[(0.06, 0.05), (0.24, 0.95), (0.50, 0.34), (0.76, 0.95), (0.94, 0.05)]],
    "a": [
        [(0.22, 0.38), (0.46, 0.28), (0.70, 0.33), (0.78, 0.48), (0.78, 0.95)],
        [(0.78, 0.58), (0.36, 0.58), (0.18, 0.68), (0.18, 0.84), (0.36, 0.95), (0.64, 0.94), (0.78, 0.82)],
    ],
    "b": [
        [(0.20, 0.05), (0.20, 0.95)],
        [(0.20, 0.46), (0.36, 0.32), (0.62, 0.32), (0.80, 0.46), (0.84, 0.64), (0.80, 0.84), (0.62, 0.95), (0.36, 0.95), (0.20, 0.82)],
    ],
    "c": [[(0.82, 0.42), (0.66, 0.31), (0.42, 0.31), (0.22, 0.44), (0.16, 0.63), (0.22, 0.84), (0.42, 0.95), (0.66, 0.95), (0.82, 0.84)]],
    "e": [[(0.18, 0.62), (0.84, 0.62), (0.82, 0.44), (0.66, 0.31), (0.42, 0.31), (0.22, 0.44), (0.16, 0.63), (0.22, 0.84), (0.44, 0.95), (0.68, 0.95), (0.82, 0.85)]],
    "f": [[(0.76, 0.08), (0.58, 0.05), (0.44, 0.14), (0.42, 0.32), (0.42, 0.95)], [(0.20, 0.36), (0.72, 0.36)]],
    "h": [[(0.20, 0.05), (0.20, 0.95)], [(0.20, 0.48), (0.38, 0.32), (0.64, 0.32), (0.78, 0.46), (0.80, 0.95)]],
    "i": [[(0.50, 0.34), (0.50, 0.95)], [(0.50, 0.10), (0.50, 0.14)]],
    "p": [
        [(0.20, 0.32), (0.20, 1.12)],
        [(0.20, 0.46), (0.36, 0.32), (0.62, 0.32), (0.80, 0.46), (0.84, 0.64), (0.80, 0.84), (0.62, 0.95), (0.36, 0.95), (0.20, 0.82)],
    ],
    "s": [[(0.78, 0.40), (0.62, 0.31), (0.38, 0.31), (0.22, 0.40), (0.22, 0.53), (0.46, 0.61), (0.72, 0.68), (0.80, 0.80), (0.68, 0.94), (0.42, 0.96), (0.22, 0.88)]],
    "t": [[(0.44, 0.10), (0.44, 0.82), (0.54, 0.94), (0.74, 0.94)], [(0.20, 0.34), (0.72, 0.34)]],
}

CHAR_ADV = {
    "I": 0.62, "i": 0.42, "f": 0.64, "t": 0.68, "W": 1.16,
    "A": 0.96, "S": 0.92, "E": 0.88, "F": 0.86, "Q": 0.98, "R": 0.92, "D": 0.94, "T": 0.88,
}


def dist_seg(px, py, ax, ay, bx, by):
    vx, vy = bx - ax, by - ay
    wx, wy = px - ax, py - ay
    l2 = vx * vx + vy * vy
    if l2 <= 1e-12:
        return math.hypot(wx, wy)
    t = max(0.0, min(1.0, (wx * vx + wy * vy) / l2))
    return math.hypot(px - (ax + t * vx), py - (ay + t * vy))


class Canvas:
    def __init__(self, w: int, h: int):
        self.w = w
        self.h = h
        self.buf = bytearray(w * h * 4)

    def blend(self, x: int, y: int, r: int, g: int, b: int, a: int):
        if x < 0 or y < 0 or x >= self.w or y >= self.h or a <= 0:
            return
        i = (y * self.w + x) * 4
        if a >= 255:
            self.buf[i] = r
            self.buf[i + 1] = g
            self.buf[i + 2] = b
            self.buf[i + 3] = 255
            return
        da = self.buf[i + 3]
        if da == 0:
            self.buf[i] = r
            self.buf[i + 1] = g
            self.buf[i + 2] = b
            self.buf[i + 3] = a
            return
        inv = 255 - a
        oa = a + (da * inv + 127) // 255
        if oa <= 0:
            return
        self.buf[i] = (r * a + self.buf[i] * da * inv // 255 + oa // 2) // oa
        self.buf[i + 1] = (g * a + self.buf[i + 1] * da * inv // 255 + oa // 2) // oa
        self.buf[i + 2] = (b * a + self.buf[i + 2] * da * inv // 255 + oa // 2) // oa
        self.buf[i + 3] = min(255, oa)

    def fill_round_rect_grad(self, x0, y0, x1, y1, rad, top_col, bot_col, border_col=None, border_w=0.0):
        ix0 = max(0, int(math.floor(x0 - 1)))
        iy0 = max(0, int(math.floor(y0 - 1)))
        ix1 = min(self.w, int(math.ceil(x1 + 1)))
        iy1 = min(self.h, int(math.ceil(y1 + 1)))
        cx = (x0 + x1) * 0.5
        cy = (y0 + y1) * 0.5
        hx = max(0.5, (x1 - x0) * 0.5 - rad)
        hy = max(0.5, (y1 - y0) * 0.5 - rad)
        inv_h = 1.0 / max(1.0, (y1 - y0))
        tr, tg, tb, ta = top_col
        br, bg, bb, ba = bot_col
        for y in range(iy0, iy1):
            py = y + 0.5
            ty = max(0.0, min(1.0, (py - y0) * inv_h))
            r = tr + (br - tr) * ty
            g = tg + (bg - tg) * ty
            b = tb + (bb - tb) * ty
            a = ta + (ba - ta) * ty
            dy = max(0.0, abs(py - cy) - hy)
            for x in range(ix0, ix1):
                px = x + 0.5
                dx = max(0.0, abs(px - cx) - hx)
                d = math.hypot(dx, dy) - rad
                if d <= 0.75:
                    cov = max(0.0, min(1.0, 0.5 - d))
                    if border_col is not None and border_w > 0.0 and d > -border_w - 0.5:
                        bcov = max(0.0, min(1.0, d + border_w + 0.5))
                        cr, cg, cb, ca = border_col
                        mr = int(r * (1.0 - bcov) + cr * bcov)
                        mg = int(g * (1.0 - bcov) + cg * bcov)
                        mb = int(b * (1.0 - bcov) + cb * bcov)
                        ma = int((a * (1.0 - bcov) + ca * bcov) * cov)
                        self.blend(x, y, mr, mg, mb, ma)
                    else:
                        self.blend(x, y, int(r), int(g), int(b), int(a * cov))

    def stroke_capsule(self, ax, ay, bx, by, radius, color):
        ix0 = max(0, int(math.floor(min(ax, bx) - radius - 1)))
        iy0 = max(0, int(math.floor(min(ay, by) - radius - 1)))
        ix1 = min(self.w, int(math.ceil(max(ax, bx) + radius + 1)))
        iy1 = min(self.h, int(math.ceil(max(ay, by) + radius + 1)))
        r, g, b, a = color
        for y in range(iy0, iy1):
            py = y + 0.5
            for x in range(ix0, ix1):
                px = x + 0.5
                d = dist_seg(px, py, ax, ay, bx, by) - radius
                if d <= 0.75:
                    cov = max(0.0, min(1.0, 0.5 - d))
                    self.blend(x, y, r, g, b, int(a * cov))

    def stroke_polyline(self, pts, radius, color):
        if len(pts) == 1:
            self.stroke_capsule(pts[0][0], pts[0][1], pts[0][0], pts[0][1], radius, color)
            return
        for i in range(len(pts) - 1):
            self.stroke_capsule(pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1], radius, color)

    def fill_poly_aa(self, pts, color):
        xs = [p[0] for p in pts]
        ys = [p[1] for p in pts]
        ix0 = max(0, int(math.floor(min(xs) - 1)))
        iy0 = max(0, int(math.floor(min(ys) - 1)))
        ix1 = min(self.w, int(math.ceil(max(xs) + 1)))
        iy1 = min(self.h, int(math.ceil(max(ys) + 1)))
        r, g, b, a = color
        n = len(pts)
        offs = (0.25, 0.75)
        for y in range(iy0, iy1):
            for x in range(ix0, ix1):
                hits = 0
                for oy in offs:
                    py = y + oy
                    for ox in offs:
                        px = x + ox
                        inside = False
                        j = n - 1
                        for i in range(n):
                            xi, yi = pts[i]
                            xj, yj = pts[j]
                            if ((yi > py) != (yj > py)) and (px < (xj - xi) * (py - yi) / (yj - yi + 1e-12) + xi):
                                inside = not inside
                            j = i
                        if inside:
                            hits += 1
                if hits:
                    self.blend(x, y, r, g, b, (a * hits) // 4)

    def stroke_rect(self, x0: int, y0: int, x1: int, y1: int, thick: int, color):
        r, g, b, a = color
        for y in range(y0, y1):
            for x in range(x0, x1):
                if (x - x0) < thick or (x1 - 1 - x) < thick or (y - y0) < thick or (y1 - 1 - y) < thick:
                    self.blend(x, y, r, g, b, a)

    def draw_vector_text(self, text: str, cx: float, cy: float, h_px: float, stroke_r: float = None, color=(246, 248, 252, 255)):
        if not text:
            return
        if stroke_r is None:
            stroke_r = max(1.15, h_px * 0.088)
        spacing = h_px * 0.16
        widths = [h_px * 0.72 * CHAR_ADV.get(ch, 0.86) for ch in text]
        total_w = sum(widths) + spacing * max(0, len(text) - 1)
        x_cur = cx - total_w * 0.5
        y_top = cy - h_px * 0.5
        for ch, cw in zip(text, widths):
            glyph = VECTOR_FONT.get(ch)
            if glyph:
                for poly in glyph:
                    spts = [(x_cur + px * cw, y_top + py * h_px + 1.5) for px, py in poly]
                    self.stroke_polyline(spts, stroke_r + 0.35, (0, 0, 0, 145))
                for poly in glyph:
                    fpts = [(x_cur + px * cw, y_top + py * h_px) for px, py in poly]
                    self.stroke_polyline(fpts, stroke_r, color)
            x_cur += cw + spacing

    def draw_real_keycap(self, x0, y0, x1, y1, label="", accent=None, text_h=None, spacebar_glyph=False, shift_icon=False):
        w, h = x1 - x0, y1 - y0
        rad_out = max(5.0, min(w, h) * 0.16)
        self.fill_round_rect_grad(x0 + 1, y0 + 3, x1, y1 + 1, rad_out, (0, 0, 0, 185), (0, 0, 0, 215))
        self.fill_round_rect_grad(
            x0, y0, x1 - 1, y1 - 1, rad_out,
            (46, 50, 58, 255), (16, 18, 22, 255),
            border_col=(12, 13, 16, 255), border_w=1.8,
        )
        if accent is not None:
            ar, ag, ab, aa = accent
            bar_x0 = x0 + max(6.0, w * 0.14)
            bar_x1 = x1 - 1 - max(6.0, w * 0.14)
            bar_y1 = y1 - 3.5
            bar_y0 = bar_y1 - max(2.6, h * 0.055)
            self.fill_round_rect_grad(bar_x0, bar_y0, bar_x1, bar_y1, 1.5, (ar, ag, ab, 240), (ar, ag, ab, 240))

        side_pad = max(3.5, min(w, h) * 0.105)
        top_pad = max(2.8, h * 0.065)
        bot_pad = max(6.5, h * 0.19)
        fx0, fy0, fx1, fy1 = x0 + side_pad, y0 + top_pad, x1 - 1 - side_pad, y1 - 1 - bot_pad
        rad_in = max(3.0, rad_out * 0.65)
        self.fill_round_rect_grad(
            fx0, fy0, fx1, fy1, rad_in,
            (76, 82, 94, 255), (48, 52, 60, 255),
            border_col=(118, 126, 140, 220), border_w=1.2,
        )
        spec_y = fy0 + 1.5
        self.stroke_capsule(fx0 + rad_in * 0.7, spec_y, fx1 - rad_in * 0.7, spec_y, 0.7, (175, 185, 202, 130))

        fcx = (fx0 + fx1) * 0.5
        fcy = (fy0 + fy1) * 0.5
        fw = fx1 - fx0
        fh = fy1 - fy0

        if spacebar_glyph:
            th = min(fh * 0.39, fw * 0.215)
            self.draw_vector_text("Space", fcx, fcy - fh * 0.13, th, stroke_r=max(1.05, th * 0.095))
            bw = fw * 0.54
            by = fcy + fh * 0.28
            bh = max(3.0, fh * 0.11)
            self.stroke_polyline(
                [(fcx - bw * 0.5, by - bh), (fcx - bw * 0.5, by), (fcx + bw * 0.5, by), (fcx + bw * 0.5, by - bh)],
                1.35, (235, 240, 248, 245),
            )
            return

        if shift_icon:
            s = fh * 0.28
            ax = fx0 + fw * 0.18
            ay = fcy
            pts = [
                (ax, ay - s), (ax + s * 0.85, ay + s * 0.05), (ax + s * 0.35, ay + s * 0.05),
                (ax + s * 0.35, ay + s * 0.85), (ax - s * 0.35, ay + s * 0.85),
                (ax - s * 0.35, ay + s * 0.05), (ax - s * 0.85, ay + s * 0.05), (ax, ay - s),
            ]
            self.stroke_polyline(pts, 1.3, (245, 248, 255, 255))
            th = min(fh * 0.45, fw * 0.21)
            self.draw_vector_text("Shift", fx0 + fw * 0.60, fcy, th, stroke_r=max(1.1, th * 0.09))
            return

        if label:
            if text_h is None:
                n = len(label)
                text_h = min(fh * 0.60, fw / max(0.9, n * 0.72))
            self.draw_vector_text(label, fcx, fcy, text_h)

    def draw_keycap_base(self, bx0, by0, bx1, by1, **kwargs):
        self.draw_real_keycap(bx0 * SCALE, by0 * SCALE, bx1 * SCALE, by1 * SCALE, **kwargs)

    def draw_arrow_key(self, bx0, by0, bx1, by1, direction: str):
        x0, y0, x1, y1 = bx0 * SCALE, by0 * SCALE, bx1 * SCALE, by1 * SCALE
        self.draw_real_keycap(x0, y0, x1, y1, label="")
        side_pad = max(3.5, min(x1 - x0, y1 - y0) * 0.105)
        top_pad = max(2.8, (y1 - y0) * 0.065)
        bot_pad = max(6.5, (y1 - y0) * 0.19)
        cx = (x0 + side_pad + x1 - 1 - side_pad) * 0.5
        cy = (y0 + top_pad + y1 - 1 - bot_pad) * 0.5
        s = min((x1 - x0) - 2 * side_pad, (y1 - y0) - top_pad - bot_pad) * 0.26
        if direction == "up":
            pts = [(cx, cy - s), (cx + s, cy + s * 0.75), (cx - s, cy + s * 0.75)]
        elif direction == "down":
            pts = [(cx, cy + s), (cx + s, cy - s * 0.75), (cx - s, cy - s * 0.75)]
        elif direction == "left":
            pts = [(cx - s, cy), (cx + s * 0.75, cy - s), (cx + s * 0.75, cy + s)]
        else:
            pts = [(cx + s, cy), (cx - s * 0.75, cy - s), (cx - s * 0.75, cy + s)]
        self.fill_poly_aa([(px, py + 1.5) for px, py in pts], (0, 0, 0, 150))
        self.fill_poly_aa(pts, (246, 248, 252, 255))

    def draw_wasd_cluster(self, bx0, by0, bx1, by1, spin=False):
        x0, y0, x1, y1 = bx0 * SCALE, by0 * SCALE, bx1 * SCALE, by1 * SCALE
        pad = 17.0 if spin else 1.0
        ux0, uy0, ux1, uy1 = x0 + pad, y0 + (6.0 if spin else 1.0), x1 - pad, y1 - (6.0 if spin else 1.0)
        uw, uh = ux1 - ux0, uy1 - uy0
        gap = 2.0
        kw = (uw - 2 * gap) / 3.0
        kh = (uh - gap) / 2.0
        wx0 = ux0 + kw + gap
        self.draw_real_keycap(wx0, uy0, wx0 + kw, uy0 + kh, label="W", text_h=kh * 0.44)
        ry = uy0 + kh + gap
        for idx, ch in enumerate(("A", "S", "D")):
            kx = ux0 + idx * (kw + gap)
            self.draw_real_keycap(kx, ry, kx + kw, ry + kh, label=ch, text_h=kh * 0.44)
        if spin:
            cx, cy = (x0 + x1) * 0.5, (y0 + y1) * 0.5
            rx, ry_r = (x1 - x0) * 0.47, (y1 - y0) * 0.40
            for deg_s, deg_e in [(142, 218), (-38, 38)]:
                pts = [(cx + math.cos(math.radians(d)) * rx, cy + math.sin(math.radians(d)) * ry_r) for d in range(deg_s, deg_e + 1, 4)]
                self.stroke_polyline(pts, 2.5, (230, 236, 246, 255))
            self.draw_small_tri(cx - rx * 0.80, cy - ry_r * 0.66, 7.2, "up", (242, 246, 252, 255))
            self.draw_small_tri(cx + rx * 0.80, cy + ry_r * 0.66, 7.2, "down", (242, 246, 252, 255))

    def draw_mouse(self, x0, y0, x1, y1, highlight_side=None, highlight_col=None):
        cx = (x0 + x1) * 0.5
        cy = (y0 + y1) * 0.5
        mh = (y1 - y0) - 4.0
        mw = min((x1 - x0) - 6.0, mh * 0.68)
        mx0, mx1 = cx - mw * 0.5, cx + mw * 0.5
        my0, my1 = cy - mh * 0.5, cy + mh * 0.5
        rad = mw * 0.46

        self.fill_round_rect_grad(mx0 + 1.5, my0 + 3.5, mx1 + 1.5, my1 + 2.5, rad, (0, 0, 0, 195), (0, 0, 0, 215))
        self.fill_round_rect_grad(
            mx0, my0, mx1, my1, rad,
            (86, 92, 104, 255), (34, 38, 45, 255),
            border_col=(205, 212, 224, 255), border_w=2.4,
        )

        split_y = my0 + mh * 0.46
        if highlight_side in ("left", "right") and highlight_col is not None:
            hr, hg, hb, ha = highlight_col
            ix0, ix1 = int(mx0), int(mx1)
            iy0, iy1 = int(my0), int(split_y)
            hx = max(0.5, (mx1 - mx0) * 0.5 - rad)
            hy = max(0.5, (my1 - my0) * 0.5 - rad)
            for y in range(iy0, iy1):
                py = y + 0.5
                dy = max(0.0, abs(py - cy) - hy)
                ty = max(0.0, min(1.0, (py - my0) / max(1.0, split_y - my0)))
                rr = int(min(255, hr * (1.12 - 0.18 * ty)))
                gg = int(min(255, hg * (1.12 - 0.18 * ty)))
                bb = int(min(255, hb * (1.12 - 0.18 * ty)))
                for x in range(ix0, ix1):
                    px = x + 0.5
                    if highlight_side == "left" and px > cx - 1.2:
                        continue
                    if highlight_side == "right" and px < cx + 1.2:
                        continue
                    dx = max(0.0, abs(px - cx) - hx)
                    d = math.hypot(dx, dy) - (rad - 2.6)
                    if d <= 0.5:
                        cov = max(0.0, min(1.0, 0.5 - d))
                        self.blend(x, y, rr, gg, bb, int(ha * cov))

        self.stroke_capsule(mx0 + 3.0, split_y, mx1 - 3.0, split_y, 1.1, (18, 20, 24, 255))
        self.stroke_capsule(cx, my0 + 2.5, cx, split_y, 1.1, (18, 20, 24, 255))
        ww = max(3.2, mw * 0.14)
        self.fill_round_rect_grad(cx - ww * 0.65, my0 + mh * 0.13, cx + ww * 0.65, my0 + mh * 0.37, ww * 0.5, (14, 16, 20, 255), (24, 26, 30, 255))
        self.fill_round_rect_grad(cx - ww * 0.42, my0 + mh * 0.15, cx + ww * 0.42, my0 + mh * 0.35, ww * 0.35, (235, 240, 248, 255), (160, 168, 182, 255))

    def draw_small_tri(self, cx, cy, size, direction, color=(232, 238, 248, 255)):
        if direction == "left":
            pts = [(cx - size, cy), (cx + size * 0.7, cy - size), (cx + size * 0.7, cy + size)]
        elif direction == "right":
            pts = [(cx + size, cy), (cx - size * 0.7, cy - size), (cx - size * 0.7, cy + size)]
        elif direction == "up":
            pts = [(cx, cy - size), (cx - size, cy + size * 0.7), (cx + size, cy + size * 0.7)]
        else:
            pts = [(cx, cy + size), (cx - size, cy - size * 0.7), (cx + size, cy - size * 0.7)]
        self.fill_poly_aa([(px, py + 1.5) for px, py in pts], (0, 0, 0, 155))
        self.fill_poly_aa(pts, color)

    def draw_mouse_move(self, bx0, by0, bx1, by1, mode: str):
        x0, y0, x1, y1 = bx0 * SCALE, by0 * SCALE, bx1 * SCALE, by1 * SCALE
        cx, cy = (x0 + x1) * 0.5, (y0 + y1) * 0.5
        if mode == "spin":
            self.draw_mouse(cx - 26, y0 + 8, cx + 26, y1 - 8)
            rx, ry_r = (x1 - x0) * 0.44, (y1 - y0) * 0.40
            for deg_s, deg_e in [(142, 218), (-38, 38)]:
                pts = [(cx + math.cos(math.radians(d)) * rx, cy + math.sin(math.radians(d)) * ry_r) for d in range(deg_s, deg_e + 1, 4)]
                self.stroke_polyline(pts, 2.6, (230, 236, 246, 255))
            self.draw_small_tri(cx - rx * 0.80, cy - ry_r * 0.66, 7.5, "up")
            self.draw_small_tri(cx + rx * 0.80, cy + ry_r * 0.66, 7.5, "down")
        elif mode == "ud":
            self.draw_small_tri(x0 + 20, cy, 10.0, "down")
            self.draw_mouse(cx - 24, y0 + 2, cx + 24, y1 - 2)
            self.draw_small_tri(x1 - 20, cy, 10.0, "up")
        else:
            self.draw_mouse(cx - 22, y0 + 2, cx + 22, y1 - 2)
            self.draw_small_tri(x0 + 10, cy, 7.5, "left")
            self.draw_small_tri(x1 - 10, cy, 7.5, "right")

    def save_png(self, path: Path):
        def chunk(tag: bytes, data: bytes) -> bytes:
            return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

        raw = bytearray()
        stride = self.w * 4
        for y in range(self.h):
            raw.append(0)
            raw.extend(self.buf[y * stride : (y + 1) * stride])
        ihdr = struct.pack(">IIBBBBB", self.w, self.h, 8, 6, 0, 0, 0)
        png = b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) + chunk(b"IDAT", zlib.compress(bytes(raw), 6)) + chunk(b"IEND", b"")
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(png)


def build_atlas(out_png: Path):
    c = Canvas(W, H)

    # ROW 0
    c.draw_wasd_cluster(3, 3, 37, 26, spin=True)
    c.draw_mouse_move(40, 3, 74, 26, "spin")
    c.draw_small_tri(81 * SCALE, 12 * SCALE, 10.5, "left")
    c.draw_keycap_base(86, 4, 106, 20, label="A")
    c.draw_keycap_base(110, 4, 128, 20, label="A")
    c.draw_keycap_base(130, 4, 148, 20, label="D")
    c.draw_keycap_base(153, 4, 173, 20, label="D")
    c.draw_small_tri(178 * SCALE, 12 * SCALE, 10.5, "right")
    c.draw_keycap_base(185, 2, 204, 21, label="E", accent=(235, 86, 78, 255))
    c.draw_arrow_key(207, 2, 226, 20, "down")
    c.draw_mouse_move(229, 4, 249, 20, "omni")

    # ROW 1
    c.draw_keycap_base(5, 30, 34, 46, shift_icon=True)
    c.draw_keycap_base(41, 30, 70, 46, label="Q")
    c.draw_keycap_base(77, 30, 106, 46, label="F")
    c.draw_keycap_base(113, 30, 142, 46, label="R")
    c.draw_arrow_key(148, 28, 166, 47, "left")
    c.draw_wasd_cluster(169, 30, 189, 46, spin=False)
    c.draw_arrow_key(192, 28, 210, 47, "right")
    c.draw_mouse(213 * SCALE, 28 * SCALE, 232 * SCALE, 47 * SCALE, highlight_side="left", highlight_col=(240, 118, 210, 255))
    c.draw_mouse(234 * SCALE, 28 * SCALE, 252 * SCALE, 47 * SCALE, highlight_side="right", highlight_col=(80, 232, 152, 255))

    # ROW 2
    c.draw_arrow_key(2, 50, 21, 68, "up")
    c.draw_keycap_base(24, 50, 43, 69, spacebar_glyph=True, accent=(96, 168, 250, 255))
    c.draw_small_tri(49 * SCALE, 59 * SCALE, 9.5, "down")
    c.draw_keycap_base(54, 51, 67, 67, label="S")
    c.draw_keycap_base(68, 51, 81, 67, label="W")
    c.draw_small_tri(86 * SCALE, 59 * SCALE, 9.5, "up")
    c.draw_mouse_move(94, 51, 139, 67, "ud")
    c.draw_keycap_base(144, 51, 161, 63, label="Esc", text_h=17.0)
    c.draw_keycap_base(167, 51, 184, 61, label="Tab", text_h=15.0)
    c.stroke_rect(190 * SCALE, 51 * SCALE, 198 * SCALE, 60 * SCALE, 4, (240, 240, 240, 255))

    c.save_png(out_png)


def main():
    root = Path(__file__).resolve().parent.parent
    tex_dir = root / "games" / "jackass-pc" / "textures"
    tex_dir.mkdir(parents=True, exist_ok=True)
    out_png = tex_dir / f"{KEY_HEX}.png"
    build_atlas(out_png)
    tsv_path = tex_dir / "textures_index.tsv"
    tsv_path.write_text(
        "# key_hex\twidth\theight\tmtime_ns\tsize_bytes\trel_path\n"
        f"{KEY_HEX}\t{W_BASE}\t{H_BASE}\t0\t0\t{KEY_HEX}.png\n",
        encoding="utf-8",
    )
    (tex_dir / ".prompts_v2").write_text("v2\n", encoding="utf-8")
    print(f"Generated 4x HD PC prompt atlas: {out_png} ({W}x{H})")
    print(f"Generated index: {tsv_path}")


if __name__ == "__main__":
    main()
