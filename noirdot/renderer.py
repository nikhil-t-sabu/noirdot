import math
from PIL import Image, ImageDraw, ImageFont
import config


def get_hexagon_points(center_x, center_y, size):
    """Calculates the 6 points for a flat-topped hexagon."""
    points = []
    for i in range(6):
        angle_deg = 60 * i
        angle_rad = math.pi / 180 * angle_deg
        points.append(
            (
                center_x + size * math.cos(angle_rad),
                center_y + size * math.sin(angle_rad),
            )
        )
    return points


def render_sheet(samples, palette):
    page_size = (config.mm_to_px(config.PAGE_W_MM), config.mm_to_px(config.PAGE_H_MM))
    canvas = Image.new("RGB", page_size, config.BG_COLOR)
    draw = ImageDraw.Draw(canvas)
    dot_rad = config.mm_to_px(config.DOT_DIA_MM) // 2
    font_size = config.mm_to_px(config.FONT_SIZE)

    try:
        font = ImageFont.truetype("arial.ttf", font_size)
    except:
        font = ImageFont.load_default()

    for s in samples:
        label = palette.get(s["rgb"], "?")
        x, y = s["x"], s["y"]

        if config.GRID_TYPE == "SQUARE":
            bbox = [x - dot_rad, y - dot_rad, x + dot_rad, y + dot_rad]
            draw.rectangle(bbox, fill=(255, 255, 255))

        elif config.GRID_TYPE == "HEX":
            # Draw a precise 6-sided polygon
            points = get_hexagon_points(x, y, dot_rad)
            draw.polygon(points, fill=(255, 255, 255))

        else:  # Default to CIRCLE
            bbox = [x - dot_rad, y - dot_rad, x + dot_rad, y + dot_rad]
            draw.ellipse(bbox, fill=(255, 255, 255))

        draw.text((x, y), str(label), fill=(0, 0, 0), font=font, anchor="mm")

    return canvas
