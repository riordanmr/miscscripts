#!/usr/bin/env python3
"""Generate 1,280 SVG speech balloons.

Run ``python3 speech_balloons.py [output_directory]``. The default output
directory is ``speech_balloons``; existing SVG files are not overwritten.
Each file name identifies the body dimensions, tail edge, position (1-8,
left to right), tail direction, and stroke width.
"""

import argparse
from pathlib import Path


HEIGHT = 240
WIDTHS = range(240, 601, 40)
STROKES = (2, 4, 6, 8)
RADIUS = 36
TAIL_HALF_WIDTH = 16
TAIL_HEIGHT = 70
TAIL_SLOPE = 45
MARGIN = 8


def balloon_svg(width, edge, position, direction, stroke):
    """Return a white, rounded-rectangle balloon with a single outlined tail."""
    left = MARGIN
    right = left + width
    top = MARGIN + (TAIL_HEIGHT if edge == "top" else 0)
    bottom = top + HEIGHT

    first_center = left + RADIUS + TAIL_HALF_WIDTH
    last_center = right - RADIUS - TAIL_HALF_WIDTH
    center = first_center + (last_center - first_center) * (position - 1) / 7
    tail_left = center - TAIL_HALF_WIDTH
    tail_right = center + TAIL_HALF_WIDTH
    tip_x = center + (-TAIL_SLOPE if direction == "left" else TAIL_SLOPE)
    tip_y = top - TAIL_HEIGHT if edge == "top" else bottom + TAIL_HEIGHT

    top_tail = (
        f"L {tail_left:g} {top} L {tip_x:g} {tip_y} L {tail_right:g} {top} "
        if edge == "top"
        else ""
    )
    bottom_tail = (
        f"L {tail_right:g} {bottom} L {tip_x:g} {tip_y} "
        f"L {tail_left:g} {bottom} "
        if edge == "bottom"
        else ""
    )
    path = (
        f"M {left + RADIUS} {top} "
        f"{top_tail}"
        f"L {right - RADIUS} {top} Q {right} {top} {right} {top + RADIUS} "
        f"L {right} {bottom - RADIUS} Q {right} {bottom} {right - RADIUS} {bottom} "
        f"{bottom_tail}"
        f"L {left + RADIUS} {bottom} Q {left} {bottom} {left} {bottom - RADIUS} "
        f"L {left} {top + RADIUS} Q {left} {top} {left + RADIUS} {top} Z"
    )
    canvas_width = width + 2 * MARGIN
    canvas_height = HEIGHT + TAIL_HEIGHT + 2 * MARGIN
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" '
        f'width="{canvas_width}" height="{canvas_height}" '
        f'viewBox="0 0 {canvas_width} {canvas_height}">\n'
        f'  <path d="{path}" fill="white" stroke="black" '
        f'stroke-width="{stroke}" stroke-linejoin="round"/>\n'
        "</svg>\n"
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "output_directory",
        nargs="?",
        type=Path,
        default=Path("speech_balloons"),
        help="directory for generated SVG files (default: speech_balloons)",
    )
    args = parser.parse_args()
    args.output_directory.mkdir(parents=True, exist_ok=True)

    count = 0
    for width in WIDTHS:
        for edge in ("top", "bottom"):
            for position in range(1, 9):
                for direction in ("left", "right"):
                    for stroke in STROKES:
                        filename = (
                            f"balloon_{width}x{HEIGHT}_{edge}_{position:02d}_"
                            f"{direction}_stroke{stroke}.svg"
                        )
                        output = args.output_directory / filename
                        with output.open("x", encoding="utf-8") as svg_file:
                            svg_file.write(
                                balloon_svg(width, edge, position, direction, stroke)
                            )
                        count += 1
    print(f"Created {count} SVG balloons in {args.output_directory}")


if __name__ == "__main__":
    main()
