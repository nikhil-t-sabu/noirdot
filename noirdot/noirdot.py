import sys
import os
import palette, layout, sampler, renderer, debug, checker


def run_pipeline(img_p, json_p):
    print("Starting NoirDot pipeline...")

    # Ensure debug directory exists
    if not os.path.exists("debug"):
        os.makedirs("debug")
        print("Debug directory created: debug/")
    else:
        print("Debug directory ready: debug/")

    # 1. Load specific pen set
    pens = palette.load_palette(json_p)
    print(f"Phase 1 completed: Loaded pen set from {json_p}")

    # 2. Layout & Quantization + Post-Cleanup Check
    raw_img = layout.apply_layout(img_p)
    clean_img = layout.snap_to_palette(raw_img, pens)
    clean_img.save("debug/debug_1_cleaned.png")

    # Perform strict palette validation after cleaning
    if not checker.verify_cleanup(clean_img, pens):
        print("❌ Phase 2 failed: Cleanup produced unauthorized colors. Aborting.")
        sys.exit(1)

    print(
        "Phase 2 completed: Layout applied, quantized, and validated (debug/debug_1_cleaned.png)"
    )

    # 3. Sampling Logic
    dots = sampler.get_grid_samples(clean_img)
    print("Phase 3 completed: Grid sampling finished")

    # 4. Debug Stages
    debug.create_grid_visual(clean_img, dots).save("debug/debug_2_grid_applied.png")
    print("Phase 4.1 completed: Grid visual saved (debug/debug_2_grid_applied.png)")
    debug.create_color_map(dots).save("debug/debug_3_colors_filled.png")
    print("Phase 4.2 completed: Color map saved (debug/debug_3_colors_filled.png)")

    # 5. Final Render
    renderer.render_sheet(dots, pens).save("noirdot_output.png")
    print("Phase 5 completed: Final render saved (noirdot_output.png)")
    print(f"✔ Pipeline executed: Artifacts saved to 'debug/' folder.")


if __name__ == "__main__":
    # Applying casting and single line check per saved preferences
    if len(sys.argv) == 3:
        run_pipeline(str(sys.argv[1]), str(sys.argv[2]))
    else:
        print("Usage: python noirdot.py <image> <palette>")
