import numpy as np
from scipy import stats
import config


def get_grid_samples(image):
    img_arr = np.array(image)
    dot_px, gap_px = config.mm_to_px(config.DOT_DIA_MM), config.mm_to_px(
        config.DOT_GAP_MM
    )
    border_px = config.mm_to_px(config.BORDER_MM)
    pitch = dot_px + gap_px

    # Logic Selector
    if config.GRID_TYPE == "SQUARE":
        h_step, v_step, has_stagger = pitch, pitch, False
    else:  # HEX and CIRCLE both use staggered math
        h_step, v_step, has_stagger = pitch, pitch * 0.866, True

    samples = []
    rows, cols = int(image.height / v_step), int(image.width / h_step)

    for r in range(rows):
        # Apply stagger only for HEX/CIRCLE on every other row
        stagger = (pitch / 2) if (has_stagger and r % 2 == 0) else 0
        for c in range(cols):
            x, y = int(c * h_step + stagger + pitch / 2), int(r * v_step + pitch / 2)

            # Boundary Check
            rad = dot_px // 2
            if (
                border_px <= x - rad
                and x + rad <= image.width - border_px
                and border_px <= y - rad
                and y + rad <= image.height - border_px
            ):

                # Sample 5x5 area for Max Color logic
                window = img_arr[y - 2 : y + 3, x - 2 : x + 3].reshape(-1, 3)
                mode_color = stats.mode(window, axis=0, keepdims=True).mode[0]
                samples.append({"x": x, "y": y, "rgb": tuple(mode_color)})

    return samples
