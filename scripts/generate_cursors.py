"""Generate the DotArrow Windows cursor pack (.cur/.ani) with SDF rendering."""
import argparse
import math
import os
import struct

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEFAULT_OUT = os.path.join(REPO_ROOT, "cursors")
SIZES = [128, 96, 64, 48, 32]
ANI_SIZES = [96, 64, 48, 32]
SS = 6
STROKE = 1.5 / 32
DARK, WHITE = (20, 23, 31), (255, 255, 255)
CYAN, RED = (56, 189, 248), (239, 68, 68)
CENTER = (0.5, 0.5)
S2 = math.sqrt(0.5)
DOT_R = 5.5 / 32  # pixel-snapped at 32px: identical dot radius in every dot cursor
TIP = 9 / 32 / S2  # arrow tip distance from dot center: 9px diagonal offset at 32px
HOT = (0.5 - 9 / 32, 0.5 - 9 / 32)  # pointer hotspot at arrow tip


# ---------- SDF primitives (negative inside) ----------
def circle(cx, cy, r):
    return lambda X, Y: np.hypot(X - cx, Y - cy) - r


def capsule(a, b, hw):
    ax, ay = a
    bx, by = b
    dx, dy = bx - ax, by - ay
    ll = dx * dx + dy * dy

    def f(X, Y):
        t = np.clip(((X - ax) * dx + (Y - ay) * dy) / ll, 0, 1)
        return np.hypot(X - (ax + t * dx), Y - (ay + t * dy)) - hw
    return f


def box(cx, cy, hx, hy):
    def f(X, Y):
        qx, qy = np.abs(X - cx) - hx, np.abs(Y - cy) - hy
        return np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)) + np.minimum(np.maximum(qx, qy), 0)
    return f


def tri(p0, p1, p2):
    pts = [p0, p1, p2]
    area = (p1[0] - p0[0]) * (p2[1] - p0[1]) - (p1[1] - p0[1]) * (p2[0] - p0[0])
    sgn = 1 if area > 0 else -1

    def f(X, Y):
        out = None
        for i in range(3):
            ax, ay = pts[i]
            bx, by = pts[(i + 1) % 3]
            ex, ey = bx - ax, by - ay
            ln = math.hypot(ex, ey)
            d = sgn * (ex * (Y - ay) - ey * (X - ax)) / ln * -1
            out = d if out is None else np.maximum(out, d)
        return out
    return f


def union(*fs):
    return lambda X, Y: np.minimum.reduce([f(X, Y) for f in fs])


def ring_arc(cx, cy, R, hw, theta0, span):
    def f(X, Y):
        ring_d = np.abs(np.hypot(X - cx, Y - cy) - R) - hw
        a = (np.arctan2(Y - cy, X - cx) - theta0) % (2 * math.pi)
        return np.maximum(ring_d, np.where(a < span, -1.0, 1.0))
    return f


def ring(cx, cy, R, hw):
    return lambda X, Y: np.abs(np.hypot(X - cx, Y - cy) - R) - hw


def head(tip, back, length, hw):
    """Arrowhead triangle with tip at `tip`, extending toward unit vector `back`."""
    bx, by = tip[0] + back[0] * length, tip[1] + back[1] * length
    nx, ny = -back[1], back[0]
    return tri(tip, (bx + nx * hw, by + ny * hw), (bx - nx * hw, by - ny * hw)), (bx, by)


def arm(center, direction, tip_dist=0.40, length=0.14, hw=0.09, stem=0.03):
    tip = (center[0] + direction[0] * tip_dist, center[1] + direction[1] * tip_dist)
    h, base = head(tip, (-direction[0], -direction[1]), length, hw)
    return union(h, capsule(base, center, stem))


def glyph(text, cx, cy, size, bold=True):
    def f(X, Y):
        n = X.shape[0]
        img = Image.new("L", (n, n), 0)
        font = ImageFont.truetype("arialbd.ttf" if bold else "arial.ttf", int(size * n))
        ImageDraw.Draw(img).text((cx * n, cy * n), text, font=font, anchor="mm", fill=255)
        return np.where(np.asarray(img) > 127, -1.0, 1.0)
    return f


# ---------- Cursor definitions: (layers, hotspot) ----------
def dot_shape():
    return circle(0.5, 0.5, DOT_R)


def dot_with_tip(direction=(-S2, -S2)):
    """Dot with a single resize-style arrow extending along `direction`."""
    tip = (0.5 + direction[0] * TIP, 0.5 + direction[1] * TIP)
    return union(dot_shape(), arm(CENTER, direction, tip_dist=TIP)), tip


def arrow_shape():
    return dot_with_tip()[0]


def arrow_layers(fill=DARK, outline=WHITE):
    return [(arrow_shape(), fill, outline)]


def badge_help():
    return [(circle(0.80, 0.80, 0.14), CYAN, WHITE), (glyph("?", 0.80, 0.81, 0.19), DARK, None)]


def badge_pin():
    h, _ = head((0.80, 0.94), (0, -1), 0.14, 0.085)
    return [(union(circle(0.80, 0.78, 0.085), h), CYAN, WHITE),
            (circle(0.80, 0.78, 0.03), WHITE, None)]


def badge_person():
    return [(circle(0.80, 0.80, 0.15), CYAN, WHITE),
            (circle(0.80, 0.765, 0.04), WHITE, None),
            (lambda X, Y: np.maximum(circle(0.80, 0.90, 0.075)(X, Y), 0.835 - Y), WHITE, None)]


def cross_shape():
    g, L, hw = 0.07, 0.20, 0.022
    return union(box(0.5, 0.5 - (g + L) / 2, hw, L / 2), box(0.5, 0.5 + (g + L) / 2, hw, L / 2),
                 box(0.5 - (g + L) / 2, 0.5, L / 2, hw), box(0.5 + (g + L) / 2, 0.5, L / 2, hw),
                 circle(0.5, 0.5, 0.03))


def beam_shape():
    return union(box(0.5, 0.5, 0.022, 0.18), box(0.5, 0.32, 0.075, 0.022), box(0.5, 0.68, 0.075, 0.022))


def resize_shape(dirs):
    return union(dot_shape(), *[arm(CENTER, d) for d in dirs])


def build(name, S, frame=0):
    layers, _ = _build(name, S, frame)
    if name == "up":
        return layers, (0.5, 0.5 - TIP)
    pointer = ("arrow", "link", "help", "working", "pen", "pin", "person")
    return layers, (HOT if name in pointer else CENTER)


def _build(name, S, frame=0):
    ph = frame * (2 * math.pi / 24)
    if name == "arrow":
        return arrow_layers(), HOT
    if name == "link":
        return [(arrow_shape(), DARK, WHITE), (circle(0.5, 0.5, 0.075), CYAN, None)], HOT
    if name == "help":
        return arrow_layers() + badge_help(), HOT
    if name == "pin":
        return arrow_layers() + badge_pin(), HOT
    if name == "person":
        return arrow_layers() + badge_person(), HOT
    if name == "working":
        return arrow_layers() + [(ring_arc(0.5, 0.5, 0.31, 0.03, ph, 1.75), CYAN, WHITE)], HOT
    if name == "busy":
        return [(dot_shape(), DARK, WHITE),
                (ring_arc(0.5, 0.5, 0.31, 0.035, ph, 1.9), CYAN, WHITE)], CENTER
    if name == "beam":
        return [(beam_shape(), DARK, WHITE)], CENTER
    if name == "cross":
        return [(cross_shape(), DARK, WHITE)], CENTER
    if name == "no":
        return [(ring(0.5, 0.5, 0.31, 0.035), RED, WHITE),
                (capsule((0.5 - 0.22, 0.5 + 0.22), (0.5 + 0.22, 0.5 - 0.22), 0.035), RED, WHITE),
                (dot_shape(), DARK, WHITE)], CENTER
    dirs = {"ns": [(0, -1), (0, 1)], "ew": [(-1, 0), (1, 0)],
            "nwse": [(-S2, -S2), (S2, S2)], "nesw": [(S2, -S2), (-S2, S2)],
            "move": [(0, -1), (0, 1), (-1, 0), (1, 0)]}
    if name in dirs:
        return [(resize_shape(dirs[name]), DARK, WHITE)], CENTER
    if name == "up":
        shape, _ = dot_with_tip((0, -1))
        return [(shape, DARK, WHITE)], (0.5, 0.5 - TIP)
    if name == "pen":
        return [(capsule((0.5, 0.5), (0.88, 0.88), 0.055), CYAN, WHITE), (arrow_shape(), DARK, WHITE)], HOT
    raise KeyError(name)


# ---------- Rendering ----------
def render(layers, S):
    N = S * SS
    c = (np.arange(N) + 0.5) / N
    X, Y = np.meshgrid(c, c)
    canvas = np.zeros((N, N, 4), np.float32)
    outer = np.zeros((N, N), bool)
    for sdf, fill, outline in layers:
        d = sdf(X, Y)
        if outline is not None:
            m = d < STROKE
            canvas[m] = (*outline, 255)
            outer |= m
        else:
            outer |= d < 0
        canvas[d < 0] = (*fill, 255)
    pm = canvas.reshape(S, SS, S, SS, 4).mean(axis=(1, 3)) / 255.0
    pm[..., :3] *= 255.0
    a = pm[..., 3]
    sh = outer.reshape(S, SS, S, SS).mean(axis=(1, 3))
    sh_img = Image.fromarray((sh * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.035 * S))
    sh = np.asarray(sh_img, np.float32) / 255.0
    dx, dy = max(1, round(0.02 * S)), max(1, round(0.03 * S))
    shifted = np.zeros_like(sh)
    shifted[dy:, dx:] = sh[:-dy, :-dx]
    sa = shifted * 0.28
    out_a = a + sa * (1 - a)
    rgb = np.where(out_a[..., None] > 0, pm[..., :3] / np.maximum(out_a[..., None], 1e-6), 0)
    res = np.zeros((S, S, 4), np.uint8)
    res[..., :3] = np.clip(rgb, 0, 255).astype(np.uint8)
    res[..., 3] = np.clip(out_a * 255 + 0.5, 0, 255).astype(np.uint8)
    res[res[..., 3] == 0, :3] = 0
    return res


# ---------- Binary writers ----------
def dib(rgba):
    h, w = rgba.shape[:2]
    bgra = rgba[..., [2, 1, 0, 3]][::-1]
    xor = np.ascontiguousarray(bgra).tobytes()
    stride = ((w + 31) // 32) * 4
    andm = bytearray()
    for row in (rgba[..., 3][::-1] == 0):
        bits = np.packbits(row.astype(np.uint8))
        andm += bytes(bits) + b"\x00" * (stride - len(bits))
    hdr = struct.pack("<IiiHHIIiiII", 40, w, h * 2, 1, 32, 0, len(xor) + len(andm), 0, 0, 0, 0)
    return hdr + xor + bytes(andm)


def cur_bytes(name, frame=0, sizes=None):
    entries, blobs = [], []
    sizes = sizes or SIZES
    for s in sizes:
        layers, hot = build(name, s, frame)
        blobs.append(dib(render(layers, s)))
        hx = min(s - 1, round(hot[0] * s))
        hy = min(s - 1, round(hot[1] * s))
        entries.append((s, hx, hy))
    off = 6 + 16 * len(sizes)
    out = struct.pack("<HHH", 0, 2, len(sizes))
    for (s, hx, hy), b in zip(entries, blobs):
        out += struct.pack("<BBBBHHII", s if s < 256 else 0, s if s < 256 else 0, 0, 0, hx, hy, len(b), off)
        off += len(b)
    return out + b"".join(blobs)


def ani_bytes(name, frames=24, rate=2):
    anih = struct.pack("<9I", 36, frames, frames, 0, 0, 32, 1, rate, 1)
    fram = b"fram"
    for f in range(frames):
        c = cur_bytes(name, f, ANI_SIZES)  # 128px frames make Windows LoadCursor reject .ani
        fram += b"icon" + struct.pack("<I", len(c)) + c + (b"\x00" if len(c) & 1 else b"")
    body = b"ACON" + b"anih" + struct.pack("<I", 36) + anih + b"LIST" + struct.pack("<I", len(fram)) + fram
    return b"RIFF" + struct.pack("<I", len(body)) + body


FILES = [  # (registry key, file, build name, animated)
    ("Arrow", "dot_arrow.cur", "arrow", False),
    ("Help", "dot_help.cur", "help", False),
    ("AppStarting", "dot_working.ani", "working", True),
    ("Wait", "dot_busy.ani", "busy", True),
    ("Crosshair", "dot_cross.cur", "cross", False),
    ("IBeam", "dot_beam.cur", "beam", False),
    ("NWPen", "dot_pen.cur", "pen", False),
    ("No", "dot_no.cur", "no", False),
    ("SizeNS", "dot_ns.cur", "ns", False),
    ("SizeWE", "dot_ew.cur", "ew", False),
    ("SizeNWSE", "dot_nwse.cur", "nwse", False),
    ("SizeNESW", "dot_nesw.cur", "nesw", False),
    ("SizeAll", "dot_move.cur", "move", False),
    ("UpArrow", "dot_up.cur", "up", False),
    ("Hand", "dot_link.cur", "link", False),
    ("Pin", "dot_pin.cur", "pin", False),
    ("Person", "dot_person.cur", "person", False),
]


def main():
    parser = argparse.ArgumentParser(description="Generate DotArrow Windows cursor pack.")
    parser.add_argument("--out", default=DEFAULT_OUT, help="Output directory for .cur and .ani files")
    args = parser.parse_args()
    os.makedirs(args.out, exist_ok=True)
    for _, fname, name, animated in FILES:
        data = ani_bytes(name) if animated else cur_bytes(name)
        with open(os.path.join(args.out, fname), "wb") as fh:
            fh.write(data)
        print(f"wrote {fname} ({len(data)} bytes)")


if __name__ == "__main__":
    main()
