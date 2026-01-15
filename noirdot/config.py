# Constants for NoirDot Engine
DPI = 300
PAGE_W_MM, PAGE_H_MM = 210, 297
BORDER_MM = 5
DOT_DIA_MM = 4
DOT_GAP_MM = 0.8  # NEW: Space between the edges of the circles
BG_COLOR = (0, 0, 0)  # Black

# GRID_TYPE options: "HEX", "SQUARE", "CIRCLE"
GRID_TYPE = "SQUARE"


def mm_to_px(mm):
    return int((mm / 25.4) * DPI)
