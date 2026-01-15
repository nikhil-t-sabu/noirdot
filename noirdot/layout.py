import numpy as np
from PIL import Image, ImageOps, ImageFilter
import config


def apply_layout(image_path):
    page_size = (config.mm_to_px(config.PAGE_W_MM), config.mm_to_px(config.PAGE_H_MM))
    border = config.mm_to_px(config.BORDER_MM)

    with Image.open(image_path).convert("RGB") as img:
        safe_zone = (page_size[0] - 2 * border, page_size[1] - 2 * border)
        content = ImageOps.contain(img, safe_zone, Image.Resampling.NEAREST)
        return ImageOps.pad(content, page_size, color=config.BG_COLOR)


def snap_to_palette(image, pen_map):
    # 1. Fast Denoising (Local Dominance)
    # MedianFilter(size=3) looks at a 3x3 neighborhood (9 pixels).
    # It removes stray pixels that don't match their neighbors.
    denoised = image.filter(ImageFilter.MedianFilter(size=3))

    # 2. Fast Quantization (Palette Snapping)
    # We create a 1-pixel "Palette Image" containing your pen colors
    colors = list(pen_map.keys())
    palette_img = Image.new("P", (1, 1))

    # PIL requires a 768-value list (256 colors * RGB)
    full_palette = []
    for c in colors:
        full_palette.extend(c)
    full_palette.extend([0] * (768 - len(full_palette)))

    palette_img.putpalette(full_palette)

    # Snap the image to the palette with ZERO dithering to prevent graininess
    return denoised.quantize(palette=palette_img, dither=0).convert("RGB")
