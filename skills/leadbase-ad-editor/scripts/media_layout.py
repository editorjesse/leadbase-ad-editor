#!/usr/bin/env python3
"""Initial uniform portrait cover/crop geometry; no person detection or rendering."""
import argparse
import json
import math


def cover_plan(sw, sh, width=1080, height=1920, face=None, margin=64):
    values = [sw, sh, width, height, margin]
    if not all(math.isfinite(v) for v in values) or min(sw, sh, width, height) <= 0:
        raise ValueError("Dimensions must be finite and positive")
    if width >= height or margin < 0 or margin * 2 >= width:
        raise ValueError("Use a portrait canvas and a valid square interior margin")
    scale = max(width / sw, height / sh)
    square_top = (height - width) / 2
    bounds = (margin, square_top + margin, width - margin, square_top + width - margin)
    feasible = None
    transformed = None
    if face is not None:
        x, y, w, h = face
        if not all(math.isfinite(v) for v in face) or min(w, h) <= 0:
            raise ValueError("Face rectangle must be finite and positive")
        if x < 0 or y < 0 or x + w > sw or y + h > sh:
            raise ValueError("Face rectangle lies outside the upright source")
        # A little extra proportional zoom may create the crop travel needed
        # to move a high/low face into the centered square without adding bars.
        required = scale
        constraints = [(bounds[0], x), (width - bounds[2], sw - x - w),
                       (bounds[1], y), (height - bounds[3], sh - y - h)]
        for clearance, source_space in constraints:
            if source_space > 0:
                required = max(required, clearance / source_space)
            elif clearance > 0:
                required = math.inf
        max_scale = min((bounds[2] - bounds[0]) / w, (bounds[3] - bounds[1]) / h)
        if required <= max_scale:
            scale = required
    scaled_w, scaled_h = sw * scale, sh * scale
    crop_x, crop_y = (scaled_w - width) / 2, (scaled_h - height) / 2
    if face is not None:
        fx, fy, fw, fh = x * scale, y * scale, w * scale, h * scale
        xlo, xhi = max(0, fx + fw - bounds[2]), min(scaled_w - width, fx - bounds[0])
        ylo, yhi = max(0, fy + fh - bounds[3]), min(scaled_h - height, fy - bounds[1])
        feasible = xlo <= xhi and ylo <= yhi
        # Prefer face center above the caption zone, subject to actual feasible bounds.
        desired_x, desired_y = fx + fw / 2 - width / 2, fy + fh / 2 - height * 0.43
        if feasible:
            crop_x = max(xlo, min(desired_x, xhi))
            crop_y = max(ylo, min(desired_y, yhi))
        else:
            crop_x = max(0, min(desired_x, scaled_w - width))
            crop_y = max(0, min(desired_y, scaled_h - height))
        transformed = [fx - crop_x, fy - crop_y, fw, fh]
    return {
        "source_display_size": [sw, sh], "output_size": [width, height],
        "uniform_scale": scale, "scaled_size": [scaled_w, scaled_h],
        "crop_origin": [crop_x, crop_y], "safe_square_interior": list(bounds),
        "face_output_rect": transformed, "face_can_fit_safe_square": feasible,
        "requires_visual_check": True,
        "note": "Use upright, square-pixel source dimensions. Inspect movement and caption clearance; this does not track people.",
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source_width", type=int)
    parser.add_argument("source_height", type=int)
    parser.add_argument("--width", type=int, default=1080)
    parser.add_argument("--height", type=int, default=1920)
    parser.add_argument("--face", type=float, nargs=4, metavar=("X", "Y", "W", "H"))
    parser.add_argument("--margin", type=int, default=64)
    args = parser.parse_args()
    try:
        plan = cover_plan(args.source_width, args.source_height, args.width, args.height, args.face, args.margin)
    except ValueError as exc:
        parser.error(str(exc))
    print(json.dumps(plan, indent=2))


if __name__ == "__main__":
    main()
