# /// script
# requires-python = ">=3.12"
# dependencies = ["numpy", "pillow"]
# ///
"""Build scans-derived/ from scans/: plates with insets painted out.

Plate 12 (M) has a 400 ft/in sub-plan inset in its lower right. It lies in
the part of the plate no other plate covers, so it would show in the mosaic.
This paints the inset's box with the plate's own paper colour (the median of
a ring just outside the box). atlas.toml points [plate.12] at the result.

    uv run make_derived_scans.py
"""

from pathlib import Path

import numpy as np
from PIL import Image

Image.MAX_IMAGE_PIXELS = None
HERE = Path(__file__).parent
BLANK = {12: [(4880, 3500, 6380, 5110)]}  # plate: boxes in its scan pixels
RING = 60


def main():
    out_dir = HERE / "scans-derived"
    out_dir.mkdir(exist_ok=True)
    for plate, boxes in BLANK.items():
        im = np.array(Image.open(HERE / "scans" / f"plate-{plate}.jpg").convert("RGB"))
        for x0, y0, x1, y1 in boxes:
            ring = np.concatenate([
                im[y0 - RING:y0, x0:x1].reshape(-1, 3),
                im[y0:y1, x0 - RING:x0].reshape(-1, 3),
                im[y0:y1, x1:x1 + RING].reshape(-1, 3),
            ])
            im[y0:y1, x0:x1] = np.median(ring, axis=0).astype(np.uint8)
        Image.fromarray(im).save(out_dir / f"plate-{plate}.jpg", quality=95)
        print(f"wrote scans-derived/plate-{plate}.jpg ({len(boxes)} box)")


if __name__ == "__main__":
    main()
