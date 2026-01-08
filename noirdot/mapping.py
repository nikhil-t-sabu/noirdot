from .utils import luminance
from .bucketing import assign_tone_buckets


def assign_palette(dots, palette, bucket_count):
    dot_tones = [luminance(rgb) for _, _, rgb in dots]
    pal_tones = [p["tone"] for p in palette]

    dot_bucket = assign_tone_buckets(dot_tones, bucket_count)
    pal_bucket = assign_tone_buckets(pal_tones, bucket_count)

    for p in palette:
        p["bucket"] = pal_bucket(p["tone"])

    mapped = []
    for x, y, rgb in dots:
        tb = dot_bucket(luminance(rgb))
        choices = [p for p in palette if p["bucket"] == tb]
        chosen = min(choices, key=lambda p: abs(p["tone"] - luminance(rgb)))
        mapped.append((x, y, chosen))

    return mapped
