"""Render GitHub README showcase images and animated GIFs from the live cursor SDFs."""
import os
import sys

from PIL import Image, ImageDraw, ImageFont

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
REPO_ROOT = os.path.dirname(SCRIPT_DIR)
ASSETS_DIR = os.path.join(REPO_ROOT, "assets")
sys.path.insert(0, SCRIPT_DIR)

import generate_cursors as gc  # noqa: E402


def load_font(name, size):
    for path in (
        os.path.join(os.environ.get("SystemRoot", r"C:\Windows"), "Fonts", name),
        name,
    ):
        if os.path.exists(path):
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()


FONT_TITLE = load_font("segoeuib.ttf", 52)
FONT_H2 = load_font("segoeuib.ttf", 22)
FONT_SUB = load_font("segoeui.ttf", 20)
FONT_LABEL = load_font("segoeui.ttf", 14)
FONT_LABEL_B = load_font("segoeuib.ttf", 14)
FONT_CHIP = load_font("segoeuib.ttf", 13)
FONT_MONO = load_font("consola.ttf", 14)


def cursor_img(name, size, frame=0):
    layers, _ = gc.build(name, size, frame)
    return Image.fromarray(gc.render(layers, size), "RGBA")


def draw_dot_grid(draw, x0, y0, x1, y1, color, step=24):
    for y in range(y0 + step // 2, y1, step):
        for x in range(x0 + step // 2, x1, step):
            draw.ellipse([x - 1, y - 1, x + 1, y + 1], fill=color)


def paste_centered(base, overlay, cx, cy):
    w, h = overlay.size
    base.alpha_composite(overlay, (int(cx - w // 2), int(cy - h // 2)))


def render_hero():
    W, H = 1280, 420
    split = 710
    img = Image.new("RGBA", (W, H), "#0D1117")
    d = ImageDraw.Draw(img)

    # Split light half on right
    d.rectangle([split, 0, W, H], fill="#F4F6F9")
    draw_dot_grid(d, 0, 0, split, H, (38, 46, 62, 255), step=26)
    draw_dot_grid(d, split, 0, W, H, (214, 220, 230, 255), step=26)

    # Top accent bar
    d.rectangle([0, 0, W, 4], fill="#38BDF8")
    d.line([(split, 0), (split, H)], fill=(56, 189, 248, 90), width=2)

    # Left typography
    x_pad = 58
    d.text((x_pad, 62), "DotArrow Cursors", font=FONT_TITLE, fill="#F8FAFC")
    d.text(
        (x_pad, 132),
        "Minimal geometric dot-and-arrow cursor pack",
        font=FONT_SUB,
        fill="#94A3B8",
    )
    d.text(
        (x_pad, 160),
        "Built from analytical SDFs for Windows 11 HiDPI displays.",
        font=FONT_SUB,
        fill="#94A3B8",
    )

    # Feature chips
    chips = ["17 Cursors", "32 - 128px HiDPI", "30fps Animated", "No Admin Needed"]
    cx = x_pad
    cy = 222
    for text in chips:
        bbox = d.textbbox((0, 0), text, font=FONT_CHIP)
        tw = bbox[2] - bbox[0]
        bw = tw + 24
        d.rounded_rectangle([cx, cy, cx + bw, cy + 30], radius=15, fill="#161D29", outline="#283449", width=1)
        d.text((cx + 12, cy + 7), text, font=FONT_CHIP, fill="#E2E8F0")
        cx += bw + 10

    # Mini dark showcase tiles at bottom-left
    dark_items = [("arrow", "Arrow"), ("link", "Link"), ("working", "Working"), ("busy", "Wait"), ("move", "Move")]
    tx = x_pad
    ty = 282
    for name, label in dark_items:
        d.rounded_rectangle([tx, ty, tx + 108, ty + 104], radius=14, fill="#141A24", outline="#243044", width=1)
        paste_centered(img, cursor_img(name, 64, frame=4), tx + 54, ty + 42)
        bbox = d.textbbox((0, 0), label, font=FONT_LABEL)
        d.text((tx + 54 - (bbox[2] - bbox[0]) // 2, ty + 76), label, font=FONT_LABEL, fill="#94A3B8")
        tx += 120

    # Right panel: hero close-up cards on light background
    # Main hero card featuring Arrow + Hand + Move evenly spaced inside [split+44, W-44]
    d.rounded_rectangle([split + 44, 42, W - 44, 250], radius=20, fill="#FFFFFF", outline="#DDE3EC", width=2)
    d.text((split + 68, 60), "Signature Silhouette", font=FONT_LABEL_B, fill="#64748B")
    card_cx = (split + 44 + W - 44) // 2
    paste_centered(img, cursor_img("arrow", 120), card_cx - 146, 154)
    paste_centered(img, cursor_img("link", 120), card_cx, 154)
    paste_centered(img, cursor_img("move", 104), card_cx + 146, 154)

    # Bottom row on light panel
    light_items = [("ns", "SizeNS"), ("ew", "SizeWE"), ("nwse", "Diag"), ("beam", "IBeam"), ("no", "No")]
    lx = split + 44
    ly = 274
    card_w = 88
    gap = 10
    for name, label in light_items:
        d.rounded_rectangle([lx, ly, lx + card_w, ly + 106], radius=14, fill="#FFFFFF", outline="#DDE3EC", width=1)
        paste_centered(img, cursor_img(name, 56), lx + card_w // 2, ly + 42)
        bbox = d.textbbox((0, 0), label, font=FONT_LABEL)
        d.text((lx + card_w // 2 - (bbox[2] - bbox[0]) // 2, ly + 78), label, font=FONT_LABEL, fill="#475569")
        lx += card_w + gap

    img.convert("RGB").save(os.path.join(ASSETS_DIR, "hero.png"), optimize=True)


def render_showcase():
    W = 1280
    cols = 6
    rows = (len(gc.FILES) + cols - 1) // cols
    pad_x = 40
    card_w = (W - pad_x * 2 - (cols - 1) * 14) // cols
    card_h = 116
    panel_h = 68 + rows * (card_h + 14) + 22
    H = panel_h * 2 + 24

    img = Image.new("RGBA", (W, H), "#090C10")
    d = ImageDraw.Draw(img)

    panels = [
        (0, "Dark Surface Preview", "#0E131B", "#161D29", "#253044", "#E2E8F0", "#94A3B8"),
        (panel_h + 24, "Light Surface Preview", "#F4F6F9", "#FFFFFF", "#DDE3EC", "#0F172A", "#475569"),
    ]

    # Pre-render 68px cursors once
    rendered = [(key, cursor_img(name, 68, frame=4)) for key, _, name, _ in gc.FILES]

    for y0, title, bg, tile_bg, border, title_fg, label_fg in panels:
        d.rounded_rectangle([12, y0 + 8, W - 12, y0 + panel_h - 4], radius=18, fill=bg, outline=border, width=1)
        d.text((pad_x, y0 + 26), title, font=FONT_H2, fill=title_fg)
        for i, (key, cur) in enumerate(rendered):
            r, c = divmod(i, cols)
            tx = pad_x + c * (card_w + 14)
            ty = y0 + 68 + r * (card_h + 14)
            d.rounded_rectangle([tx, ty, tx + card_w, ty + card_h], radius=12, fill=tile_bg, outline=border, width=1)
            paste_centered(img, cur, tx + card_w // 2, ty + 46)
            bbox = d.textbbox((0, 0), key, font=FONT_LABEL)
            d.text((tx + card_w // 2 - (bbox[2] - bbox[0]) // 2, ty + 88), key, font=FONT_LABEL, fill=label_fg)

    img.convert("RGB").save(os.path.join(ASSETS_DIR, "showcase.png"), optimize=True)


def render_animations():
    W, H = 720, 210
    frames = []
    for f in range(24):
        im = Image.new("RGBA", (W, H), "#0E131B")
        d = ImageDraw.Draw(im)
        # Right half light
        d.rectangle([W // 2, 0, W, H], fill="#F4F6F9")
        d.line([(W // 2, 0), (W // 2, H)], fill="#38BDF8", width=2)

        configs = [
            (0, "Dark", "#161D29", "#263246", "#E2E8F0", "#94A3B8"),
            (W // 2, "Light", "#FFFFFF", "#DDE3EC", "#0F172A", "#475569"),
        ]
        work = cursor_img("working", 76, frame=f)
        busy = cursor_img("busy", 76, frame=f)

        for x0, mode, card_bg, border, title_fg, sub_fg in configs:
            d.text((x0 + 24, 16), f"Animated ({mode})", font=FONT_LABEL_B, fill=title_fg)
            for idx, (cur, label) in enumerate([(work, "AppStarting"), (busy, "Wait")]):
                cx = x0 + 24 + idx * 162
                cy = 46
                d.rounded_rectangle([cx, cy, cx + 148, cy + 144], radius=14, fill=card_bg, outline=border, width=1)
                paste_centered(im, cur, cx + 74, cy + 62)
                bbox = d.textbbox((0, 0), label, font=FONT_LABEL)
                d.text((cx + 74 - (bbox[2] - bbox[0]) // 2, cy + 112), label, font=FONT_LABEL, fill=sub_fg)

        frames.append(im.convert("RGB").quantize(colors=128, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE))

    frames[0].save(
        os.path.join(ASSETS_DIR, "animations.gif"),
        save_all=True,
        append_images=frames[1:],
        duration=33,
        loop=0,
        optimize=True,
    )


def render_in_context():
    W, H = 1280, 440
    img = Image.new("RGBA", (W, H), "#0B0F17")
    d = ImageDraw.Draw(img, "RGBA")

    # Left dark desktop backdrop + right light desktop backdrop
    d.rectangle([W // 2, 0, W, H], fill="#E6ECF3")
    draw_dot_grid(d, 0, 0, W // 2, H, (30, 39, 56, 255), step=22)
    draw_dot_grid(d, W // 2, 0, W, H, (206, 214, 226, 255), step=22)

    # Pre-render 48px cursors (realistic 150% DPI size)
    c_arrow = cursor_img("arrow", 48)
    c_link = cursor_img("link", 48)
    c_beam = cursor_img("beam", 48)
    c_ew = cursor_img("ew", 48)

    # Helper to draw a clean Windows 11-style mini window
    def draw_window(x0, y0, w, h, dark):
        win_bg = "#161B26" if dark else "#FFFFFF"
        bar_bg = "#1D2432" if dark else "#F1F5F9"
        border = "#2D384D" if dark else "#CBD5E1"
        fg = "#F1F5F9" if dark else "#0F172A"
        muted = "#94A3B8" if dark else "#64748B"
        input_bg = "#0E131B" if dark else "#F8FAFC"
        btn_bg = "#2563EB" if dark else "#0F172A"
        link_fg = "#38BDF8" if dark else "#0284C7"

        # Soft translucent window shadow via alpha_composite
        sh_layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        sd = ImageDraw.Draw(sh_layer)
        sd.rounded_rectangle([x0 + 5, y0 + 7, x0 + w + 5, y0 + h + 7], radius=14, fill=(15, 23, 42, 34 if not dark else 110))
        img.alpha_composite(sh_layer)
        d.rounded_rectangle([x0, y0, x0 + w, y0 + h], radius=14, fill=win_bg, outline=border, width=2)
        d.rounded_rectangle([x0, y0, x0 + w, y0 + 38], radius=14, fill=bar_bg)
        d.rectangle([x0 + 1, y0 + 24, x0 + w - 1, y0 + 38], fill=bar_bg)
        d.line([(x0, y0 + 38), (x0 + w, y0 + 38)], fill=border, width=1)
        d.text((x0 + 18, y0 + 10), "Dark Mode UI" if dark else "Light Mode UI", font=FONT_LABEL_B, fill=fg)

        # Window controls
        for idx, col in enumerate(["#475569", "#475569", "#EF4444"]):
            cx = x0 + w - 66 + idx * 20
            d.ellipse([cx, y0 + 14, cx + 10, y0 + 24], fill=col)

        # Search input box (IBeam cursor inside)
        d.text((x0 + 24, y0 + 58), "Search files", font=FONT_LABEL, fill=muted)
        d.rounded_rectangle([x0 + 24, y0 + 80, x0 + w - 24, y0 + 120], radius=8, fill=input_bg, outline=border, width=1)
        d.text((x0 + 38, y0 + 91), "dot_arrow.cur", font=FONT_MONO, fill=fg)
        paste_centered(img, c_beam, x0 + 170, y0 + 100)

        # Link row (Hand cursor hovering)
        d.text((x0 + 24, y0 + 148), "Documentation:", font=FONT_LABEL, fill=muted)
        d.text((x0 + 132, y0 + 148), "github.com/trazxdxne/dot-arrow-cursors", font=FONT_LABEL_B, fill=link_fg)
        d.line([(x0 + 132, y0 + 167), (x0 + 408, y0 + 167)], fill=link_fg, width=1)
        # Position tip of link cursor on the link
        img.alpha_composite(c_link, (x0 + 290, y0 + 152))

        # Action buttons (Arrow cursor hovering primary button)
        d.rounded_rectangle([x0 + 24, y0 + 204, x0 + 174, y0 + 244], radius=9, fill=btn_bg)
        d.text((x0 + 54, y0 + 215), "Apply Theme", font=FONT_LABEL_B, fill="#FFFFFF")
        img.alpha_composite(c_arrow, (x0 + 148, y0 + 220))

        d.rounded_rectangle([x0 + 188, y0 + 204, x0 + 330, y0 + 244], radius=9, fill=bar_bg, outline=border, width=1)
        d.text((x0 + 214, y0 + 215), "Restore Stock", font=FONT_LABEL_B, fill=fg)

        # Status bar
        d.text((x0 + 24, y0 + h - 34), "Resize edge hotspot aligned on border", font=FONT_LABEL, fill=muted)

        # Resize cursor centered directly on right edge of window
        paste_centered(img, c_ew, x0 + w, y0 + h // 2 + 12)

    draw_window(46, 56, 528, 326, dark=True)
    draw_window(W // 2 + 46, 56, 528, 326, dark=False)

    img.convert("RGB").save(os.path.join(ASSETS_DIR, "in-context.png"), optimize=True)


def render_social_preview():
    """1280x640 Open Graph / GitHub Social Preview image with safe margins."""
    W, H = 1280, 640
    img = Image.new("RGBA", (W, H), "#0B0F17")
    d = ImageDraw.Draw(img, "RGBA")

    # Right light accent strip
    split = 740
    d.rectangle([split, 0, W, H], fill="#F4F6F9")
    draw_dot_grid(d, 0, 0, split, H, (32, 41, 58, 255), step=28)
    draw_dot_grid(d, split, 0, W, H, (210, 218, 230, 255), step=28)
    d.rectangle([0, 0, W, 6], fill="#38BDF8")
    d.line([(split, 0), (split, H)], fill=(56, 189, 248, 120), width=2)

    # Left typography inside GitHub's 64px safe border
    x_pad = 72
    d.text((x_pad, 92), "DotArrow", font=load_font("segoeuib.ttf", 72), fill="#F8FAFC")
    d.text((x_pad, 174), "Cursors for Windows 11", font=load_font("segoeuib.ttf", 34), fill="#38BDF8")
    d.text((x_pad, 236), "Minimal geometric dot-and-arrow cursor pack.", font=load_font("segoeui.ttf", 22), fill="#94A3B8")
    d.text((x_pad, 268), "17 native HiDPI roles, 30fps animations, zero admin.", font=load_font("segoeui.ttf", 22), fill="#94A3B8")

    # Feature chips
    chips = ["32 - 128px HiDPI", "17 Cursors", "MIT Open Source"]
    cx = x_pad
    for text in chips:
        bbox = d.textbbox((0, 0), text, font=FONT_LABEL_B)
        bw = (bbox[2] - bbox[0]) + 28
        d.rounded_rectangle([cx, 336, cx + bw, 374], radius=19, fill="#161D29", outline="#283449", width=1)
        d.text((cx + 14, 345), text, font=FONT_LABEL_B, fill="#E2E8F0")
        cx += bw + 12

    # Bottom-left dark showcase strip
    dark_items = [("arrow", "Arrow"), ("link", "Link"), ("working", "Working"), ("busy", "Wait"), ("move", "Move")]
    tx = x_pad
    for name, label in dark_items:
        d.rounded_rectangle([tx, 418, tx + 114, 542], radius=16, fill="#141A24", outline="#253147", width=1)
        paste_centered(img, cursor_img(name, 72, frame=4), tx + 57, 466)
        bbox = d.textbbox((0, 0), label, font=FONT_LABEL)
        d.text((tx + 57 - (bbox[2] - bbox[0]) // 2, 510), label, font=FONT_LABEL, fill="#94A3B8")
        tx += 126

    # Right panel large visual showcase
    d.rounded_rectangle([split + 48, 72, W - 56, 368], radius=24, fill="#FFFFFF", outline="#DDE3EC", width=2)
    rcx = (split + 48 + W - 56) // 2
    paste_centered(img, cursor_img("arrow", 128), rcx - 122, 198)
    paste_centered(img, cursor_img("link", 128), rcx + 122, 198)
    d.text((split + 78, 314), "github.com/trazxdxne/dot-arrow-cursors", font=FONT_MONO, fill="#475569")

    # Right bottom row
    light_items = [("ns", "SizeNS"), ("ew", "SizeWE"), ("beam", "IBeam"), ("no", "No")]
    lx = split + 48
    cw = 98
    for name, label in light_items:
        d.rounded_rectangle([lx, 404, lx + cw, 542], radius=16, fill="#FFFFFF", outline="#DDE3EC", width=1)
        paste_centered(img, cursor_img(name, 64), lx + cw // 2, 460)
        bbox = d.textbbox((0, 0), label, font=FONT_LABEL)
        d.text((lx + cw // 2 - (bbox[2] - bbox[0]) // 2, 508), label, font=FONT_LABEL, fill="#475569")
        lx += cw + 14

    img.convert("RGB").save(os.path.join(ASSETS_DIR, "social-preview.png"), optimize=True)


def main():
    os.makedirs(ASSETS_DIR, exist_ok=True)
    render_hero()
    print("wrote assets/hero.png")
    render_showcase()
    print("wrote assets/showcase.png")
    render_animations()
    print("wrote assets/animations.gif")
    render_in_context()
    print("wrote assets/in-context.png")
    render_social_preview()
    print("wrote assets/social-preview.png")


if __name__ == "__main__":
    main()
