import json
from .utils import hex_to_rgb, luminance


def load_palette(path):
    with open(path, "r") as f:
        data = json.load(f)["pens"]

    palette = []
    for p in data:
        rgb = hex_to_rgb(p["color"])
        palette.append(
            {
                "label": p["label"],
                "rgb": rgb,
                "tone": luminance(rgb),
            }
        )

    return palette
