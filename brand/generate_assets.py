#!/usr/bin/env python3
"""Generate the Hikori Dev brand asset pack from the approved master logo.

Source of truth:
  brand/source/hikori-logo-master.jpg (2000x2000)

Outputs:
  brand/icons/hikori-avatar-1024.png
  brand/icons/hikori-avatar-512.png
  brand/icons/hikori-mark-transparent.png
  brand/icons/apple-touch-icon.png
  brand/icons/favicon-192x192.png
  brand/icons/favicon-32x32.png
  brand/icons/hikori-favicon.ico
  brand/logos/hikori-stacked-dark.png
  brand/logos/hikori-lockup-dark.png
  brand/logos/hikori-lockup-light.png
  brand/banners/hikori-github-banner.png
  brand/banners/hikori-og-1280x640.png
"""

from pathlib import Path
import math
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = Path(__file__).resolve().parent
MASTER_PATH = ROOT / "source" / "hikori-logo-master.jpg"

# Exact brand palette sampled from master logo
BG_DARK = (14, 18, 27)        # #0E121B — Obsidian Navy (canvas)
SURFACE_DARK = (22, 27, 38)   # #161B26 — Elevated dark surface
BORDER_DARK = (37, 44, 59)    # #252C3B — Subtle border
AMBER = (242, 154, 18)        # #F29A12 — Brand Amber (exact swatch)
AMBER_LIGHT = (246, 173, 68)  # #F6AD44 — Amber highlight
SLATE = (99, 109, 119)        # #636D77 — Slate Gray (exact swatch)
SLATE_LIGHT = (148, 160, 173) # #94A0AD — Secondary text on dark
WHITE = (255, 255, 255)       # #FFFFFF — Pure White (exact swatch)
LIGHT_CANVAS = (248, 250, 252) # #F8FAFC — Crisp light background
LIGHT_TEXT = (14, 18, 27)     # #0E121B — Primary text on light
LIGHT_MUTED = (71, 85, 105)   # #475569 — Secondary text on light

# Exact bounding boxes in 2000x2000 master image (with slight padding)
H_BOX = (760, 538, 1240, 1088)
WORDMARK_BOX = (514, 1162, 1486, 1368)
SUBTITLE_BOX = (636, 1404, 1364, 1464)

AVENIR_NEXT = "/System/Library/Fonts/Avenir Next.ttc"
SF_MONO = "/System/Library/Fonts/SFNSMono.ttf"


def load_font(path: str, size: int, index: int = 0) -> ImageFont.FreeTypeFont:
    try:
        return ImageFont.truetype(path, size, index=index)
    except Exception:
        return ImageFont.load_default()


def draw_tracked_text(
    draw: ImageDraw.ImageDraw,
    xy: tuple[float, float],
    text: str,
    font: ImageFont.FreeTypeFont,
    fill: tuple[int, int, int] | tuple[int, int, int, int],
    tracking: float = 0.0,
    anchor_x: str = "left",
) -> float:
    widths = [draw.textlength(ch, font=font) for ch in text]
    total_w = sum(widths) + tracking * max(0, len(text) - 1)
    x, y = xy
    if anchor_x == "center":
        x -= total_w / 2
    elif anchor_x == "right":
        x -= total_w
    for ch, cw in zip(text, widths):
        draw.text((x, y), ch, font=font, fill=fill)
        x += cw + tracking
    return total_w


def extract_clean_alpha(crop_rgb: Image.Image, bg: tuple[int, int, int] = BG_DARK, low: float = 10.0, high: float = 34.0) -> Image.Image:
    """Create a smooth alpha matte relative to the dark background color.

    Removes JPG compression haloing cleanly while preserving subtle internal
    anti-aliasing and gradients.
    """
    rgba = crop_rgb.convert("RGBA")
    pixels = rgba.load()
    w, h = rgba.size
    br, bg_g, bb = bg
    for y in range(h):
        for x in range(w):
            r, g, b, _ = pixels[x, y]
            # Perceptual-ish Euclidean distance from BG
            d = math.sqrt((r - br) ** 2 + (g - bg_g) ** 2 + (b - bb) ** 2)
            if d <= low:
                pixels[x, y] = (r, g, b, 0)
            elif d >= high:
                pixels[x, y] = (r, g, b, 255)
            else:
                t = (d - low) / (high - low)
                # Un-premultiply roughly against bg for clean edges
                nr = min(255, max(0, int((r - br * (1 - t)) / max(t, 0.05))))
                ng = min(255, max(0, int((g - bg_g * (1 - t)) / max(t, 0.05))))
                nb = min(255, max(0, int((b - bb * (1 - t)) / max(t, 0.05))))
                pixels[x, y] = (nr, ng, nb, int(255 * t))
    return rgba


def tight_crop_rgba(img: Image.Image, pad: int = 8) -> Image.Image:
    bbox = img.getbbox()
    if not bbox:
        return img
    x0, y0, x1, y1 = bbox
    x0 = max(0, x0 - pad)
    y0 = max(0, y0 - pad)
    x1 = min(img.width, x1 + pad)
    y1 = min(img.height, y1 + pad)
    return img.crop((x0, y0, x1, y1))


def tint_alpha(img: Image.Image, color: tuple[int, int, int]) -> Image.Image:
    r, g, b = color
    _, _, _, a = img.split()
    solid = Image.new("RGBA", img.size, (r, g, b, 255))
    solid.putalpha(a)
    return solid


def fit_height(img: Image.Image, target_h: int) -> Image.Image:
    ratio = target_h / img.height
    target_w = max(1, round(img.width * ratio))
    return img.resize((target_w, target_h), Image.Resampling.LANCZOS)


def fit_box(img: Image.Image, max_w: int, max_h: int) -> Image.Image:
    ratio = min(max_w / img.width, max_h / img.height)
    return img.resize((max(1, round(img.width * ratio)), max(1, round(img.height * ratio))), Image.Resampling.LANCZOS)


def add_subtle_glow(canvas: Image.Image, center: tuple[int, int], radius: int, color: tuple[int, int, int], max_alpha: int = 34) -> None:
    glow = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(glow)
    cx, cy = center
    d.ellipse((cx - radius, cy - radius, cx + radius, cy + radius), fill=(*color, max_alpha))
    glow = glow.filter(ImageFilter.GaussianBlur(radius=radius // 2))
    canvas.alpha_composite(glow)


def draw_subtle_grid(canvas: Image.Image, step: int = 48, alpha: int = 12) -> None:
    overlay = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(overlay)
    w, h = canvas.size
    color = (255, 255, 255, alpha)
    for x in range(0, w, step):
        d.line([(x, 0), (x, h)], fill=color, width=1)
    for y in range(0, h, step):
        d.line([(0, y), (w, y)], fill=color, width=1)
    canvas.alpha_composite(overlay)


def draw_pill(draw: ImageDraw.ImageDraw, x: int, y: int, label: str, font: ImageFont.FreeTypeFont, accent: bool = False) -> int:
    pad_x, pad_y = 14, 7
    tracking = 1.6
    text_w = sum(draw.textlength(ch, font=font) for ch in label) + tracking * max(0, len(label) - 1)
    bbox = font.getbbox("H")
    text_h = bbox[3] - bbox[1]
    w = round(text_w + pad_x * 2)
    h = round(text_h + pad_y * 2 + 2)
    if accent:
        draw.rounded_rectangle((x, y, x + w, y + h), radius=h // 2, fill=(38, 28, 16, 255), outline=(*AMBER, 150), width=1)
        color = AMBER_LIGHT
    else:
        draw.rounded_rectangle((x, y, x + w, y + h), radius=h // 2, fill=(*SURFACE_DARK, 255), outline=(*BORDER_DARK, 255), width=1)
        color = SLATE_LIGHT
    draw_tracked_text(draw, (x + pad_x, y + pad_y - bbox[1] + 1), label, font, color, tracking=tracking)
    return w


def make_avatar(mark_rgba: Image.Image, size: int, pad_ratio: float = 0.21) -> Image.Image:
    canvas = Image.new("RGBA", (size, size), (*BG_DARK, 255))
    inner = round(size * (1 - 2 * pad_ratio))
    m = fit_box(mark_rgba, inner, inner)
    px = (size - m.width) // 2
    py = (size - m.height) // 2
    # Very subtle radial depth behind the H mark
    add_subtle_glow(canvas, (size // 2, size // 2), round(size * 0.28), AMBER, max_alpha=18)
    canvas.alpha_composite(m, (px, py))
    return canvas.convert("RGB")


def main() -> None:
    master = Image.open(MASTER_PATH).convert("RGB")
    (ROOT / "icons").mkdir(parents=True, exist_ok=True)
    (ROOT / "logos").mkdir(parents=True, exist_ok=True)
    (ROOT / "banners").mkdir(parents=True, exist_ok=True)

    # Extract clean RGBA components from the 2000x2000 approved master
    h_mark = tight_crop_rgba(extract_clean_alpha(master.crop(H_BOX), low=11, high=36), pad=6)
    wordmark_white = tight_crop_rgba(extract_clean_alpha(master.crop(WORDMARK_BOX), low=18, high=55), pad=4)
    subtitle_silver = tight_crop_rgba(extract_clean_alpha(master.crop(SUBTITLE_BOX), low=14, high=46), pad=4)

    # Monochrome tinted variants for light canvas
    wordmark_dark = tint_alpha(wordmark_white, LIGHT_TEXT)
    subtitle_light_muted = tint_alpha(subtitle_silver, LIGHT_MUTED)

    # 1. Transparent H mark
    h_mark.save(ROOT / "icons" / "hikori-mark-transparent.png", "PNG")

    # 2. Square 1:1 avatars & favicons
    avatar_1024 = make_avatar(h_mark, 1024, pad_ratio=0.19)
    avatar_1024.save(ROOT / "icons" / "hikori-avatar-1024.png", "PNG")

    avatar_512 = make_avatar(h_mark, 512, pad_ratio=0.19)
    avatar_512.save(ROOT / "icons" / "hikori-avatar-512.png", "PNG")

    make_avatar(h_mark, 192, pad_ratio=0.16).save(ROOT / "icons" / "favicon-192x192.png", "PNG")
    make_avatar(h_mark, 180, pad_ratio=0.16).save(ROOT / "icons" / "apple-touch-icon.png", "PNG")
    make_avatar(h_mark, 32, pad_ratio=0.12).save(ROOT / "icons" / "favicon-32x32.png", "PNG")

    # Multi-size favicon.ico (tighter padding for small legibility)
    ico_base = make_avatar(h_mark, 256, pad_ratio=0.13)
    ico_base.save(
        ROOT / "icons" / "hikori-favicon.ico",
        format="ICO",
        sizes=[(16, 16), (32, 32), (48, 48), (64, 64)],
    )

    # 3. Clean stacked dark lockup (1024x1024, without bottom metadata bar)
    stacked = Image.new("RGBA", (1024, 1024), (*BG_DARK, 255))
    add_subtle_glow(stacked, (512, 370), 220, AMBER, max_alpha=18)
    s_mark = fit_height(h_mark, 360)
    s_word = fit_box(wordmark_white, 640, 140)
    s_sub = fit_box(subtitle_silver, 470, 34)
    total_h = s_mark.height + 58 + s_word.height + 34 + s_sub.height
    cur_y = (1024 - total_h) // 2
    stacked.alpha_composite(s_mark, ((1024 - s_mark.width) // 2, cur_y))
    cur_y += s_mark.height + 58
    stacked.alpha_composite(s_word, ((1024 - s_word.width) // 2, cur_y))
    cur_y += s_word.height + 34
    stacked.alpha_composite(s_sub, ((1024 - s_sub.width) // 2, cur_y))
    stacked.convert("RGB").save(ROOT / "logos" / "hikori-stacked-dark.png", "PNG")

    # 4. Horizontal lockup — dark (1200x360)
    lock_d = Image.new("RGBA", (1200, 360), (*BG_DARK, 255))
    add_subtle_glow(lock_d, (215, 180), 170, AMBER, max_alpha=18)
    lm = fit_height(h_mark, 200)
    lw = fit_box(wordmark_white, 640, 112)
    ls = fit_box(subtitle_silver, 470, 28)
    gap_x = 56
    text_gap_y = 22
    text_h = lw.height + text_gap_y + ls.height
    group_w = lm.width + gap_x + max(lw.width, ls.width)
    start_x = (1200 - group_w) // 2
    lock_d.alpha_composite(lm, (start_x, (360 - lm.height) // 2))
    tx = start_x + lm.width + gap_x
    ty = (360 - text_h) // 2 + 4
    lock_d.alpha_composite(lw, (tx, ty))
    lock_d.alpha_composite(ls, (tx + 2, ty + lw.height + text_gap_y))
    lock_d.convert("RGB").save(ROOT / "logos" / "hikori-lockup-dark.png", "PNG")

    # 5. Horizontal lockup — light (1200x360)
    # Uses the authentic dark emblem inside a crisp rounded square badge so
    # the white facets of the isometric H stay sharp and high-contrast.
    lock_l = Image.new("RGBA", (1200, 360), (*LIGHT_CANVAS, 255))
    badge_size = 216
    badge = Image.new("RGBA", (badge_size, badge_size), (0, 0, 0, 0))
    bd = ImageDraw.Draw(badge)
    bd.rounded_rectangle((0, 0, badge_size - 1, badge_size - 1), radius=44, fill=(*BG_DARK, 255))
    bm = fit_box(h_mark, round(badge_size * 0.64), round(badge_size * 0.64))
    badge.alpha_composite(bm, ((badge_size - bm.width) // 2, (badge_size - bm.height) // 2))

    l_word = fit_box(wordmark_dark, 620, 108)
    l_sub = fit_box(subtitle_light_muted, 460, 27)
    l_text_h = l_word.height + 22 + l_sub.height
    l_group_w = badge_size + 52 + max(l_word.width, l_sub.width)
    l_start_x = (1200 - l_group_w) // 2
    lock_l.alpha_composite(badge, (l_start_x, (360 - badge_size) // 2))
    ltx = l_start_x + badge_size + 52
    lty = (360 - l_text_h) // 2 + 4
    lock_l.alpha_composite(l_word, (ltx, lty))
    lock_l.alpha_composite(l_sub, (ltx + 2, lty + l_word.height + 22))
    lock_l.convert("RGB").save(ROOT / "logos" / "hikori-lockup-light.png", "PNG")

    # 6. GitHub Org Profile Banner (1280x360)
    banner = Image.new("RGBA", (1280, 360), (*BG_DARK, 255))
    draw_subtle_grid(banner, step=48, alpha=10)
    add_subtle_glow(banner, (190, 180), 210, AMBER, max_alpha=24)
    add_subtle_glow(banner, (1120, 90), 220, (56, 86, 128), max_alpha=22)

    bd = ImageDraw.Draw(banner)
    # Top accent hairline
    bd.rectangle((0, 0, 1280, 3), fill=AMBER)
    # Subtle outer frame line
    bd.rounded_rectangle((20, 20, 1259, 339), radius=18, outline=(*BORDER_DARK, 200), width=1)

    b_mark = fit_height(h_mark, 184)
    b_word = fit_box(wordmark_white, 430, 82)
    b_sub_font = load_font(AVENIR_NEXT, 17, index=5)  # Medium
    b_tag_font = load_font(AVENIR_NEXT, 21, index=7)  # Regular
    b_pill_font = load_font(SF_MONO, 13, index=0)

    bx = 88
    banner.alpha_composite(b_mark, (bx, (360 - b_mark.height) // 2))

    # Vertical divider
    div_x = bx + b_mark.width + 52
    bd.line([(div_x, 80), (div_x, 280)], fill=(*BORDER_DARK, 255), width=2)
    bd.rectangle((div_x - 1, 118, div_x + 1, 166), fill=AMBER)

    tx = div_x + 48
    banner.alpha_composite(b_word, (tx, 76))
    draw_tracked_text(bd, (tx + 3, 178), "DEV  ·  SOFTWARE STUDIO", b_sub_font, SLATE_LIGHT, tracking=4.4)
    bd.text((tx + 2, 214), "Independent mobile app studio building Flutter apps.", font=b_tag_font, fill=(203, 213, 225))

    px = tx + 2
    for label, is_acc in [("PRIVACY-FIRST", True), ("OFFLINE-FIRST", False), ("ANDROID & iOS", False)]:
        pw = draw_pill(bd, px, 264, label, b_pill_font, accent=is_acc)
        px += pw + 10

    # Minimal 3-color brand swatch signature in bottom-right corner
    sw_y = 300
    for i, c in enumerate([AMBER, SLATE, WHITE]):
        sx = 1170 + i * 22
        bd.rounded_rectangle((sx, sw_y, sx + 12, sw_y + 12), radius=3, fill=c)

    banner.convert("RGB").save(ROOT / "banners" / "hikori-github-banner.png", "PNG")

    # 7. Open Graph / GitHub Social Preview (1280x640)
    og = Image.new("RGBA", (1280, 640), (*BG_DARK, 255))
    draw_subtle_grid(og, step=56, alpha=11)
    add_subtle_glow(og, (290, 320), 270, AMBER, max_alpha=24)
    add_subtle_glow(og, (1080, 140), 260, (56, 86, 128), max_alpha=22)

    od = ImageDraw.Draw(og)
    od.rectangle((0, 0, 1280, 6), fill=AMBER)
    od.rounded_rectangle((32, 32, 1247, 607), radius=24, outline=(*BORDER_DARK, 210), width=1)

    o_mark = fit_height(h_mark, 290)
    o_word = fit_box(wordmark_white, 560, 108)
    o_sub_font = load_font(AVENIR_NEXT, 21, index=5)  # Medium
    o_desc_font = load_font(AVENIR_NEXT, 27, index=7) # Regular
    o_pill_font = load_font(SF_MONO, 15, index=0)
    o_foot_font = load_font(SF_MONO, 15, index=0)

    ox = 116
    og.alpha_composite(o_mark, (ox, (640 - o_mark.height) // 2 - 14))

    odiv_x = ox + o_mark.width + 64
    od.line([(odiv_x, 165), (odiv_x, 455)], fill=(*BORDER_DARK, 255), width=2)
    od.rectangle((odiv_x - 2, 220, odiv_x + 2, 296), fill=AMBER)

    otx = odiv_x + 56
    og.alpha_composite(o_word, (otx, 178))
    draw_tracked_text(od, (otx + 4, 298), "DEV  ·  SOFTWARE STUDIO", o_sub_font, SLATE_LIGHT, tracking=5.0)
    od.text((otx + 2, 352), "Privacy-first, offline-capable", font=o_desc_font, fill=(226, 232, 240))
    od.text((otx + 2, 390), "Flutter apps for Android & iOS.", font=o_desc_font, fill=(226, 232, 240))

    opx = otx + 2
    for label, is_acc in [("PRIVACY-FIRST", True), ("OFFLINE-FIRST", False), ("FLUTTER", False)]:
        pw = draw_pill(od, opx, 456, label, o_pill_font, accent=is_acc)
        opx += pw + 12

    # Footer bar matching the master logo's editorial feel
    draw_tracked_text(od, (64, 548), "HIKORI BRAND IDENTITY", o_foot_font, SLATE, tracking=2.6)
    for i, c in enumerate([AMBER, SLATE, WHITE]):
        sx = 602 + i * 28
        od.rounded_rectangle((sx, 550, sx + 16, 566), radius=3, fill=c)
    draw_tracked_text(od, (1216, 548), "fransanchezm.dev", o_foot_font, SLATE_LIGHT, tracking=1.8, anchor_x="right")

    og.convert("RGB").save(ROOT / "banners" / "hikori-og-1280x640.png", "PNG")

    print("Generated all Hikori Dev brand assets successfully.")


if __name__ == "__main__":
    main()
