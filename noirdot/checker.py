import numpy as np
from PIL import Image


def get_unique_colors(image):
    # Convert image to array and extract unique RGB rows
    pixels = np.array(image.convert("RGB")).reshape(-1, 3)
    return set(tuple(c) for c in np.unique(pixels, axis=0))


def verify_cleanup(image, pen_map):
    image_colors = get_unique_colors(image)
    valid_colors = set(pen_map.keys())

    # Black is used for the border/background, so we allow it implicitly
    valid_colors.add((0, 0, 0))

    unauthorized = image_colors - valid_colors

    if not unauthorized:
        print(f"✔ Post-Cleanup Check: Verified {len(image_colors)} valid colors.")
        return True

    print(
        f"❌ Post-Cleanup Check Failed: {len(unauthorized)} unauthorized colors found."
    )
    for c in unauthorized:
        print(f"   Illegal Hex: #{'%02x%02x%02x' % c}")
    return False
