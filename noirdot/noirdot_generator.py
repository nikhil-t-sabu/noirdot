from PIL import Image, ImageDraw, ImageFont
import json
import math
import os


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


def temperature(rgb):
    r, g, b = rgb
    if r - b > 15:
        return "warm"
    if b - r > 15:
        return "cool"
    return "neutral"


DPI = 300

PAGE_W_CM = 21.0
PAGE_H_CM = 29.7
MARGIN_CM = 1.0
ASPECT = math.sqrt(2)

DOT_MM = 3.0
GAP_MM = 0.6

SAMPLE_RADIUS_FACTOR = 0.5
VARIANCE_THRESHOLD = 900

BG_COLOR = "#000000"
DOT_COLOR = "#ffffff"
TEXT_COLOR = "#000000"

DEBUG_DIR = "debug"
FONT_PATH = None
TEXT_SCALE = 0.6

BUCKET_VARIANTS = [6, 7, 8]


def prepare_page(path):
    img = Image.open(path).convert("RGB")

    w, h = img.size
    if abs((h / w) - ASPECT) > 0.05:
        if h / w < ASPECT:
            nh = int(w * ASPECT)
            canvas = Image.new("RGB", (w, nh), hex_to_rgb(BG_COLOR))
            canvas.paste(img, (0, (nh - h) // 2))
            img = canvas
        else:
            nw = int(h / ASPECT)
            canvas = Image.new("RGB", (nw, h), hex_to_rgb(BG_COLOR))
            canvas.paste(img, ((nw - w) // 2, 0))
            img = canvas

    page_w = cm_to_px(PAGE_W_CM, DPI)
    page_h = cm_to_px(PAGE_H_CM, DPI)
    margin = cm_to_px(MARGIN_CM, DPI)

    draw_w = page_w - 2 * margin
    draw_h = page_h - 2 * margin

    img = img.resize((draw_w, draw_h), Image.LANCZOS)

    page = Image.new("RGB", (page_w, page_h), hex_to_rgb(BG_COLOR))
    page.paste(img, (margin, margin))

    return page


def load_palette(path):
    with open(path, "r") as f:
        raw = json.load(f)["pens"]

    palette = []
    for p in raw:
        rgb = hex_to_rgb(p["color"])
        palette.append(
            {
                "label": p["label"],
                "rgb": rgb,
                "tone": luminance(rgb),
                "temp": temperature(rgb),
            }
        )

    return palette


def generate_grid(w, h, dot_px, gap_px):
    step = dot_px + gap_px
    row_step = int(step * 0.866)
    rad = dot_px // 2

    y = rad
    row = 0

    while y < h - rad:
        x = rad + (step // 2 if row % 2 else 0)
        while x < w - rad:
            yield x, y
            x += step
        y += row_step
        row += 1


def average_sample(img, x, y, r):
    w, h = img.size
    rs = gs = bs = c = 0

    for dy in range(-r, r + 1):
        for dx in range(-r, r + 1):
            px = min(max(x + dx, 0), w - 1)
            py = min(max(y + dy, 0), h - 1)
            pr, pg, pb = img.getpixel((px, py))
            rs += pr
            gs += pg
            bs += pb
            c += 1

    return (rs // c, gs // c, bs // c)


def stabilize(samples, width_est):
    out = []
    n = len(samples)

    for i, (x, y, rgb) in enumerate(samples):
        rs = gs = bs = var = c = 0
        r, g, b = rgb

        for j in range(max(0, i - width_est), min(n, i + width_est + 1)):
            _, _, (rr, gg, bb) = samples[j]
            rs += rr
            gs += gg
            bs += bb
            var += (r - rr) ** 2 + (g - gg) ** 2 + (b - bb) ** 2
            c += 1

        if var / c < VARIANCE_THRESHOLD:
            out.append((x, y, (rs // c, gs // c, bs // c)))
        else:
            out.append((x, y, rgb))

    return out


def bucketize(values, buckets):
    sorted_vals = sorted(values)
    cuts = [sorted_vals[int(len(sorted_vals) * i / buckets)] for i in range(buckets)]

    def assign(v):
        for i in range(buckets - 1):
            if v < cuts[i + 1]:
                return i
        return buckets - 1

    return assign


def assign_palette(dots, palette, buckets):
    dot_tones = [luminance(rgb) for _, _, rgb in dots]
    pal_tones = [p["tone"] for p in palette]

    dot_bucket = bucketize(dot_tones, buckets)
    pal_bucket = bucketize(pal_tones, buckets)

    for p in palette:
        p["bucket"] = pal_bucket(p["tone"])

    out = []
    for x, y, rgb in dots:
        tb = dot_bucket(luminance(rgb))
        candidates = [p for p in palette if p["bucket"] == tb]

        dot_temp = temperature(rgb)
        if dot_temp != "neutral":
            biased = [p for p in candidates if p["temp"] == dot_temp]
            if biased:
                candidates = biased

        chosen = min(candidates, key=lambda p: abs(luminance(rgb) - p["tone"]))

        out.append((x, y, chosen))

    return out


def render(page, dots, out_path):
    w, h = page.size
    dot_px = mm_to_px(DOT_MM, DPI)
    rad = dot_px // 2

    img = Image.new("RGB", (w, h), hex_to_rgb(BG_COLOR))
    draw = ImageDraw.Draw(img)

    font_size = int(dot_px * TEXT_SCALE)
    font = (
        ImageFont.truetype(FONT_PATH, font_size)
        if FONT_PATH
        else ImageFont.load_default()
    )

    for x, y, p in dots:
        draw.ellipse((x - rad, y - rad, x + rad, y + rad), fill=hex_to_rgb(DOT_COLOR))

        l, t, r, b = draw.textbbox((0, 0), p["label"], font=font)
        draw.text(
            (x - (r - l) / 2, y - (b - t) / 2),
            p["label"],
            fill=hex_to_rgb(TEXT_COLOR),
            font=font,
        )

    img.save(out_path, dpi=(DPI, DPI))


def noirdot(image_path, palette_path):
    os.makedirs(DEBUG_DIR, exist_ok=True)

    page = prepare_page(image_path)
    page.save(f"{DEBUG_DIR}/01_prepared.png", dpi=(DPI, DPI))

    palette = load_palette(palette_path)

    dot_px = mm_to_px(DOT_MM, DPI)
    gap_px = mm_to_px(GAP_MM, DPI)
    sample_r = max(1, int(dot_px * SAMPLE_RADIUS_FACTOR))

    raw = []
    for x, y in generate_grid(*page.size, dot_px, gap_px):
        raw.append((x, y, average_sample(page, x, y, sample_r)))

    width_est = int(page.size[0] / (dot_px + gap_px))
    dots = stabilize(raw, width_est)

    for buckets in BUCKET_VARIANTS:
        mapped = assign_palette(dots, palette, buckets)
        render(page, mapped, f"noirdot_{buckets}_buckets.png")

    print("✔ Generated 6 / 7 / 8 bucket variants")


noirdot(image_path="test_image/test_image_2.jpg", palette_path="palette.json")
