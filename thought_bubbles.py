#!/usr/bin/env python3
"""Generate SVG thought bubbles.  For each combination of text box dimensions, 
tail edge, tail direction, and stroke width, an SVG file is generated.

Run ``python3 thought_bubbles.py [output_directory]``. The default output
directory is ``thought_bubbles``; matching existing SVG files are overwritten.
Each file name identifies the text box dimensions, tail edge, the direction in
which the tail trails, and stroke width. A text box of the named dimensions,
placed at (36, 36) for bottom tails or (36, 136) for top tails, fits entirely
inside the cloud.

For use in graphic novels.
Mark Riordan and GitHub Copilot. 2026-12-30
"""

import argparse
from pathlib import Path

from speech_balloons import HEIGHT, STROKES, WIDTHS


MARGIN = 36  # room around the text box for the puffs and stroke
PADDING = 6  # minimum clearance between the text box and the outline
CORNER = 44
PUFF_LENGTH = 70
PUFF_SIZES = (1.0, 1.2, 0.85, 1.1, 0.9)  # uneven puffs look more cloud-like
PUFF_RADIUS = 0.62  # arc radius as a fraction of its chord
TAIL_SPACE = 136
TAIL_INSET = 100
# (horizontal drift, distance from the text box, radius)
TAIL_CIRCLES = ((0, 62, 18), (30, 96, 12), (54, 122, 7))


def side_puffs(start, end, first_size):
    """Return arc commands for the scalloped side running from start to end."""
    dx = end[0] - start[0]
    dy = end[1] - start[1]
    length = abs(dx) + abs(dy)
    count = max(1, round(length / PUFF_LENGTH))
    sizes = [PUFF_SIZES[(first_size + i) % len(PUFF_SIZES)] for i in range(count)]

    commands = []
    covered = 0.0
    for size in sizes:
        covered += size
        fraction = covered / sum(sizes)
        radius = PUFF_RADIUS * length * size / sum(sizes)
        commands.append(
            f"A {radius:.2f} {radius:.2f} 0 0 1 "
            f"{start[0] + dx * fraction:.2f} {start[1] + dy * fraction:.2f}"
        )
    return " ".join(commands)


def corner_puff(end):
    """Return a semicircular arc command that wraps around a corner."""
    radius = CORNER / 2**0.5
    return f"A {radius:.2f} {radius:.2f} 0 0 1 {end[0]} {end[1]}"


def cloud_path(left, top, width, height):
    """Return a closed, clockwise cloud outline around the given text box."""
    left -= PADDING
    top -= PADDING
    right = left + width + 2 * PADDING
    bottom = top + height + 2 * PADDING

    return " ".join(
        (
            f"M {left + CORNER} {top}",
            side_puffs((left + CORNER, top), (right - CORNER, top), 0),
            corner_puff((right, top + CORNER)),
            side_puffs((right, top + CORNER), (right, bottom - CORNER), 1),
            corner_puff((right - CORNER, bottom)),
            side_puffs((right - CORNER, bottom), (left + CORNER, bottom), 2),
            corner_puff((left, bottom - CORNER)),
            side_puffs((left, bottom - CORNER), (left, top + CORNER), 3),
            corner_puff((left + CORNER, top)),
            "Z",
        )
    )


def thought_bubble_svg(width, edge, direction, stroke):
    """Return a white cloud with a trail of shrinking circles."""
    box_top = TAIL_SPACE if edge == "top" else MARGIN
    canvas_width = width + 2 * MARGIN
    canvas_height = HEIGHT + MARGIN + TAIL_SPACE

    anchor_x = MARGIN + (TAIL_INSET if direction == "left" else width - TAIL_INSET)
    drift_sign = -1 if direction == "left" else 1
    circles = ""
    for drift, distance, radius in TAIL_CIRCLES:
        center_y = box_top - distance if edge == "top" else box_top + HEIGHT + distance
        circles += (
            f'    <circle cx="{anchor_x + drift_sign * drift}" cy="{center_y}" '
            f'r="{radius}"/>\n'
        )

    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" '
        f'width="{canvas_width}" height="{canvas_height}" '
        f'viewBox="0 0 {canvas_width} {canvas_height}">\n'
        f'  <g fill="white" stroke="black" stroke-width="{stroke}" '
        f'stroke-linejoin="round">\n'
        f'    <path d="{cloud_path(MARGIN, box_top, width, HEIGHT)}"/>\n'
        f"{circles}"
        "  </g>\n"
        "</svg>\n"
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "output_directory",
        nargs="?",
        type=Path,
        default=Path("thought_bubbles"),
        help="directory for generated SVG files (default: thought_bubbles)",
    )
    args = parser.parse_args()
    args.output_directory.mkdir(parents=True, exist_ok=True)

    count = 0
    for width in WIDTHS:
        for edge in ("top", "bottom"):
            for direction in ("left", "right"):
                for stroke in STROKES:
                    filename = (
                        f"thought_{width}x{HEIGHT}_{edge}_{direction}_"
                        f"stroke{stroke}.svg"
                    )
                    (args.output_directory / filename).write_text(
                        thought_bubble_svg(width, edge, direction, stroke),
                        encoding="utf-8",
                    )
                    count += 1
    print(f"Created {count} SVG thought bubbles in {args.output_directory}")


if __name__ == "__main__":
    main()
