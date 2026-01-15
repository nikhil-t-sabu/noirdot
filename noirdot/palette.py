import json


def load_palette(path):
    with open(path, "r") as f:
        data = json.load(f)

    # Map RGB Tuple -> Label
    return {
        tuple(int(p["color"].lstrip("#")[i : i + 2], 16) for i in (0, 2, 4)): p["label"]
        for p in data["pens"]
    }
