import numpy as np
import config
import math


def get_grid_samples(image):
    img_arr = np.array(image)
    border_px = int(config.mm_to_px(config.BORDER_MM))

    # 1. Physical properties from config
    dot_px = int(config.mm_to_px(config.DOT_DIA_MM))
    gap_px = int(config.mm_to_px(config.DOT_GAP_MM))
    rad = dot_px // 2

    # 2. Horizontal Pitch (Static for all types)
    h_pitch = dot_px + gap_px

    # 3. Isolated Vertical Pitch & Row Logic
    if str(config.GRID_TYPE) == "HEX":
        v_pitch = dot_px / 2 + gap_px * 0.5
        h_pitch = dot_px + gap_px * 2 + dot_px / 2
        is_hex = True
    elif str(config.GRID_TYPE) == "SQUARE":
        v_pitch = dot_px + gap_px
        is_hex = False
    else:
        v_pitch = dot_px + gap_px
        is_hex = False

    # 4. Canvas Calculation
    canvas_w = image.width - (2 * border_px)
    canvas_h = image.height - (2 * border_px)

    cols = int((canvas_w - dot_px) // h_pitch) + 1
    rows = int((canvas_h - dot_px) // v_pitch) + 1

    # --- ADDITION START: Calculate alignment offsets ---
    # Determine actual width/height used by the grid to find the remainder
    used_w = ((cols - 1) * h_pitch) + dot_px
    used_h = ((rows - 1) * v_pitch) + dot_px

    # Add stagger allowance to width if hex
    if is_hex and rows > 1:
        used_w += h_pitch / 2

    # Calculate offset to distribute the remaining space evenly
    off_x = (canvas_w - used_w) / 2
    off_y = (canvas_h - used_h) / 2
    # --- ADDITION END ---

    samples = []
    for r in range(rows):
        stagger = (h_pitch / 2) if (is_hex and r % 2 != 0) else 0

        for c in range(cols):
            # Apply off_x and off_y to the start position
            x = int(border_px + off_x + rad + (c * h_pitch) + stagger)
            y = int(border_px + off_y + rad + (r * v_pitch))

            # Boundary Check: Center +/- radius
            if (
                border_px <= x - rad
                and x + rad <= image.width - border_px
                and border_px <= y - rad
                and y + rad <= image.height - border_px
            ):

                rgb = tuple(img_arr[y, x])
                samples.append({"x": x, "y": y, "rgb": rgb, "size_px": dot_px})

    return samples
