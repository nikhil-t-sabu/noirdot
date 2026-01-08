def log(msg):
    print(f"[NoirDot] {msg}")


def hex_to_rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i : i + 2], 16) for i in (0, 2, 4))


def cm_to_px(cm, dpi):
    return int(cm * dpi / 2.54)


def mm_to_px(mm, dpi):
    return int(mm * dpi / 25.4)


def luminance(rgb):
    r, g, b = rgb
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def normalize_tones(tones, precision=12):
    """
    Compress tones into perceptually stable bands.
    """
    t_min = min(tones)
    t_max = max(tones)

    if t_max - t_min < 1e-6:
        return tones

    return [round((t - t_min) / (t_max - t_min) * precision) / precision for t in tones]
