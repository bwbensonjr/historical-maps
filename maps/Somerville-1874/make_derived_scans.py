# /// script
# requires-python = ">=3.12"
# dependencies = ["numpy", "pillow"]
# ///
"""Build scans-derived/ from scans/: the plates atlas.toml actually reads.

Two changes to the original scans:

- Pink is toned down. The plates hand-colour ward and city boundaries as
  bright pink lines, which run along many seams, and plate A also tints its
  streets pink. Pale pink fills fade to the paper's cream; strong boundary
  lines become a light grey line, so the wards stay visible without the
  colour. Dark ink is left alone.
- Plate 12 (M) has a 400 ft/in sub-plan inset in its lower right, in the
  part of the plate no other plate covers. Its box is painted with the
  plate's paper colour (the median of a ring just outside the box).

    uv run make_derived_scans.py
"""

from pathlib import Path

import numpy as np
from PIL import Image

Image.MAX_IMAGE_PIXELS = None
HERE = Path(__file__).parent
PLATES = range(1, 13)
BLANK = {12: [(4880, 3500, 6380, 5110)]}  # plate: boxes in its scan pixels
RING = 60

# PIL HSV scale (0-255). Paper is about hue 20-30, saturation 30-50; the
# boundary lines are hue 240-255 / 0-12 at saturation 130-165.
PINK_HUE_LO, PINK_HUE_HI = 236, 13  # wraps through 0
FRINGE_HUE_HI, FRINGE_SAT = 19, 42   # orange-pink line fringes, above paper saturation
MIN_VALUE = 110                      # darker pixels are ink
FADE_FROM, FADE_SPAN = 25, 50        # saturation ramp to full fade
GREY_FROM, GREY_SPAN = 90, 50        # saturation ramp to full darkening
PAPER_HUE, OUT_SAT, DARKEN = 25, 20, 0.12


def tone_down_pink(rgb):
    hsv = np.array(Image.fromarray(rgb).convert("HSV"), dtype=np.float32)
    h, s, v = hsv[..., 0], hsv[..., 1], hsv[..., 2]
    pink = ((h >= PINK_HUE_LO) | (h <= PINK_HUE_HI)) & (v >= MIN_VALUE)
    pink |= (h > PINK_HUE_HI) & (h <= FRINGE_HUE_HI) & (s >= FRINGE_SAT) & (v >= MIN_VALUE)
    fade = np.where(pink, np.clip((s - FADE_FROM) / FADE_SPAN, 0, 1), 0)
    grey = np.where(pink, np.clip((s - GREY_FROM) / GREY_SPAN, 0, 1), 0)
    hsv[..., 0] = np.where(fade > 0, PAPER_HUE, h)
    hsv[..., 1] = s * (1 - fade) + OUT_SAT * fade
    hsv[..., 2] = v * (1 - DARKEN * grey)
    out = Image.fromarray(np.clip(hsv, 0, 255).astype(np.uint8), "HSV").convert("RGB")
    return np.array(out), float((fade > 0).mean())


def blank_boxes(im, boxes):
    for x0, y0, x1, y1 in boxes:
        ring = np.concatenate([
            im[y0 - RING:y0, x0:x1].reshape(-1, 3),
            im[y0:y1, x0 - RING:x0].reshape(-1, 3),
            im[y0:y1, x1:x1 + RING].reshape(-1, 3),
        ])
        im[y0:y1, x0:x1] = np.median(ring, axis=0).astype(np.uint8)


def main():
    out_dir = HERE / "scans-derived"
    out_dir.mkdir(exist_ok=True)
    for plate in PLATES:
        im = np.array(Image.open(HERE / "scans" / f"plate-{plate}.jpg").convert("RGB"))
        blank_boxes(im, BLANK.get(plate, []))
        im, frac = tone_down_pink(im)
        Image.fromarray(im).save(out_dir / f"plate-{plate}.jpg", quality=95)
        print(f"wrote scans-derived/plate-{plate}.jpg ({frac:.1%} pixels recoloured)")


if __name__ == "__main__":
    main()
