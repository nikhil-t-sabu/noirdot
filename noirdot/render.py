from PIL import Image, ImageDraw, ImageFont
from .config import (
    DPI,
    DOT_DIAMETER_MM,
    BACKGROUND_COLOR_HEX,
    DOT_FILL_COLOR_HEX,
    TEXT_COLOR_HEX,
    FONT_PATH,
    TEXT_SCALE,
)
from .utils import mm_to_px, hex_to_rgb


def render(page, dots, out_path):
    w, h = page.size
    dot_px = mm_to_px(DOT_DIAMETER_MM, DPI)
    radius = dot_px // 2

    img = Image.new("RGB", (w, h), hex_to_rgb(BACKGROUND_COLOR_HEX))
    draw = ImageDraw.Draw(img)

    font_size = int(dot_px * TEXT_SCALE)
    font = (
        ImageFont.truetype(FONT_PATH, font_size)
        if FONT_PATH
        else ImageFont.load_default()
    )

    for x, y, p in dots:
        draw.ellipse(
            (x - radius, y - radius, x + radius, y + radius),
            fill=hex_to_rgb(DOT_FILL_COLOR_HEX),
        )

        l, t, r, b = draw.textbbox((0, 0), p["label"], font=font)
        draw.text(
            (x - (r - l) / 2, y - (b - t) / 2),
            p["label"],
            fill=hex_to_rgb(TEXT_COLOR_HEX),
            font=font,
        )

    img.save(out_path, dpi=(DPI, DPI))
