# /// script
# requires-python = ">=3.12"
# dependencies = ["numpy", "pillow"]
# ///
"""Build scans-full/index-park.jpg (plate 37) from the full-resolution index.

Crops the index to the Public Garden and Common, then desaturates the red
ward-boundary lines so they read as muted paper-toned lines in the mosaic.

    uv run make_index_park.py
"""

from pathlib import Path

import numpy as np
from PIL import Image

Image.MAX_IMAGE_PIXELS = None
HERE = Path(__file__).parent
CROP = (5200, 2365, 7470, 4230)  # keep in step with [plate.37] in atlas.toml
PAPER_HUE, PAPER_SAT = 30, 45  # PIL HSV scale (0-255), the index's paper tone


def main():
    im = Image.open(HERE / "scans-full" / "index.jpg").crop(CROP)
    hsv = np.array(im.convert("HSV")).astype(np.float32)
    h, s = hsv[..., 0], hsv[..., 1]
    redness = (h < 14) | (h > 238)
    # Soft weight: pink fringes fade in, the saturated line core is fully replaced.
    w = np.where(redness, np.clip((s - 70) / 60, 0, 1), 0)
    hsv[..., 0] = np.where(w > 0, PAPER_HUE, h)
    hsv[..., 1] = s * (1 - w) + PAPER_SAT * w
    out = Image.fromarray(hsv.astype(np.uint8), "HSV").convert("RGB")
    out.save(HERE / "scans-full" / "index-park.jpg", quality=95)
    print(f"wrote index-park.jpg {out.size}, {float((w > 0).mean()):.1%} pixels desaturated")


if __name__ == "__main__":
    main()
