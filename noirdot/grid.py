def generate_grid(
    page_width,
    page_height,
    margin_px,
    dot_px,
    gap_px,
):
    step = dot_px + gap_px
    row_step = int(step * 0.866)
    radius = dot_px // 2

    y = margin_px + radius
    row = 0

    while y < page_height - margin_px - radius:
        x = margin_px + radius + (step // 2 if row % 2 else 0)
        while x < page_width - margin_px - radius:
            yield x, y
            x += step
        y += row_step
        row += 1
