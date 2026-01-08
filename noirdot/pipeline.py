import os
from .config import (
    DPI,
    DEBUG_OUTPUT_DIR,
    DOT_DIAMETER_MM,
    DOT_GAP_MM,
    SAMPLE_RADIUS_FACTOR,
    TONE_BUCKET_VARIANTS,
    PAGE_MARGIN_CM,
    NOIRDOT_OUTPUT_DIR,
)
from .utils import mm_to_px, luminance, log, cm_to_px, normalize_tones
from .page import prepare_page
from .palette import load_palette
from .grid import generate_grid
from .sampling import average_sample, stabilize
from .bucketing import assign_tone_buckets
from .mapping import assign_palette
from .render import render
from .debug import draw_dot_layout, draw_tone_map, draw_palette_map


def run_noirdot(input_image_path, palette_json_path):
    os.makedirs(DEBUG_OUTPUT_DIR, exist_ok=True)
    log("Starting pipeline")

    page = prepare_page(input_image_path)
    page.save(f"{DEBUG_OUTPUT_DIR}/01_prepared.png", dpi=(DPI, DPI))
    log("Page prepared")

    palette = load_palette(palette_json_path)
    log(f"Palette loaded ({len(palette)} colors)")

    dot_px = mm_to_px(DOT_DIAMETER_MM, DPI)
    gap_px = mm_to_px(DOT_GAP_MM, DPI)
    radius = dot_px // 2
    sample_r = max(1, int(dot_px * SAMPLE_RADIUS_FACTOR))

    margin_px = cm_to_px(PAGE_MARGIN_CM, DPI)

    dot_positions = list(
        generate_grid(
            page.size[0],
            page.size[1],
            margin_px,
            dot_px,
            gap_px,
        )
    )

    log(f"Dot grid generated ({len(dot_positions)} dots)")

    draw_dot_layout(
        page,
        dot_positions,
        radius,
        f"{DEBUG_OUTPUT_DIR}/02_dot_layout.png",
    )

    log("Dot layout debug saved")

    raw = []
    for x, y in dot_positions:
        rgb = average_sample(page, x, y, sample_r)
        raw.append((x, y, rgb))
    log("Dot sampling completed")

    approx_row_width = int(page.size[0] / (dot_px + gap_px))
    stabilized = stabilize(raw, approx_row_width)
    log("Local stability completed")

    for bucket_count in TONE_BUCKET_VARIANTS:
        log(f"Processing tone buckets = {bucket_count}")

        raw_tones = [luminance(rgb) for _, _, rgb in stabilized]
        norm_tones = normalize_tones(raw_tones, precision=12)

        tone_bucket = assign_tone_buckets(norm_tones, bucket_count)

        toned = [
            (x, y, tone_bucket(luminance(rgb)), bucket_count)
            for x, y, rgb in stabilized
        ]

        draw_tone_map(
            page.size,
            toned,
            radius,
            f"{DEBUG_OUTPUT_DIR}/03_tone_map_{bucket_count}.png",
        )
        log(f"Tone map saved ({bucket_count} buckets)")

        mapped = assign_palette(stabilized, palette, bucket_count)

        draw_palette_map(
            page.size,
            mapped,
            radius,
            f"{DEBUG_OUTPUT_DIR}/04_palette_map_{bucket_count}.png",
        )

        render(page, mapped, f"{NOIRDOT_OUTPUT_DIR}/noirdot_{bucket_count}_buckets.png")
        log(f"Final render saved ({bucket_count} buckets)")

    log("Pipeline completed successfully")
