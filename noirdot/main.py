import argparse
from .pipeline import run_noirdot


def parse_args():
    parser = argparse.ArgumentParser(
        description="NoirDot – Screenprint-style dot rendering engine"
    )

    parser.add_argument("--input_img", required=True)
    parser.add_argument("--palette_json", required=True)

    return parser.parse_args()


def main():
    args = parse_args()
    run_noirdot(
        input_image_path=args.input_img,
        palette_json_path=args.palette_json,
    )
