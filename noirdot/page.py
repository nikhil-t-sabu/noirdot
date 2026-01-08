from PIL import Image
from .config import (
    DPI,
    PAGE_WIDTH_CM,
    PAGE_HEIGHT_CM,
    PAGE_MARGIN_CM,
    PAGE_ASPECT_RATIO,
    BACKGROUND_COLOR_HEX,
)
from .utils import cm_to_px, hex_to_rgb


def prepare_page(image_path):
    img = Image.open(image_path).convert("RGB")
    w, h = img.size

    if abs((h / w) - PAGE_ASPECT_RATIO) > 0.05:
        if h / w < PAGE_ASPECT_RATIO:
            new_h = int(w * PAGE_ASPECT_RATIO)
            canvas = Image.new("RGB", (w, new_h), hex_to_rgb(BACKGROUND_COLOR_HEX))
            canvas.paste(img, (0, (new_h - h) // 2))
            img = canvas
        else:
            new_w = int(h / PAGE_ASPECT_RATIO)
            canvas = Image.new("RGB", (new_w, h), hex_to_rgb(BACKGROUND_COLOR_HEX))
            canvas.paste(img, ((new_w - w) // 2, 0))
            img = canvas

    page_w_px = cm_to_px(PAGE_WIDTH_CM, DPI)
    page_h_px = cm_to_px(PAGE_HEIGHT_CM, DPI)
    margin_px = cm_to_px(PAGE_MARGIN_CM, DPI)

    draw_w = page_w_px - 2 * margin_px
    draw_h = page_h_px - 2 * margin_px

    img = img.resize((draw_w, draw_h), Image.LANCZOS)

    page = Image.new(
        "RGB",
        (page_w_px, page_h_px),
        hex_to_rgb(BACKGROUND_COLOR_HEX),
    )
    page.paste(img, (margin_px, margin_px))

    return page
