#!/usr/bin/env python3
"""
PLATES
=============================================================================
Turns the six source photographs into the flat duotone plates the page uses.

WHY THIS EXISTS AS A SCRIPT
  The treatment is the design, not a one-off edit: flat tone steps between the
  site's ink and its paper, no colour, no gradient. Keeping it here means the
  plates can be regenerated if the palette changes, and that the page's look is
  documented rather than locked inside six binaries.

THE TREATMENT
  1. cover-crop to the tile's shape, so nothing is letterboxed or squashed
  2. contrast boost around mid-grey, to push the geometry forward
  3. a median pass, to remove the noise that resampling leaves behind
  4. posterise to N tone steps, mapped linearly from ink to paper

  Step 3 is not cosmetic. Posterising noise turns every edge into speckle, and
  speckle is expensive: without it these files are 5-8x larger.

WHY PNG AND NOT JPEG
  An image with five flat tones is not a photograph any more, it is a drawing.
  A palette PNG stores it exactly, at roughly a sixth of the size a JPEG needs
  to approximate it, and it has no ringing around the hard edges — which is the
  whole point of the treatment.

    python3 scripts/make-plates.py

SOURCE
  Put the six originals in `.plates-src/` as `plate-<n>.jpg`. They are not
  committed; only the processed PNGs in `media/` are.
"""

import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, ".plates-src")
OUT = os.path.join(ROOT, "media")

# The six plates, in the order they appear on the page.
PLATES = [7, 3, 21, 8, 12, 4]

# The page's own paper and ink. Sampling them here is what makes the plates sit
# in the mosaic instead of on top of it.
PAPER = (247, 247, 245)
INK = (17, 17, 17)

TONE_STEPS = 5
CONTRAST = 1.18
MEDIAN = 5
SQUARE = 1100


def cover(im, w, h):
    """Crop to the target box the way `object-fit: cover` would."""
    r = max(w / im.width, h / im.height)
    im = im.resize((max(1, int(im.width * r)), max(1, int(im.height * r))),
                   Image.LANCZOS)
    left = (im.width - w) // 2
    top = (im.height - h) // 2
    return im.crop((left, top, left + w, top + h))


def flatten(im):
    from PIL import ImageFilter

    g = im.convert("L")
    g = g.point([max(0, min(255, int((i - 128) * CONTRAST + 128)))
                 for i in range(256)])
    if MEDIAN:
        g = g.filter(ImageFilter.MedianFilter(size=MEDIAN))

    step = 255 / (TONE_STEPS - 1)
    g = g.point([min(TONE_STEPS - 1, int(round(i / step))) for i in range(256)])

    out = Image.new("L", g.size)
    px, op = g.load(), out.load()
    for y in range(g.size[1]):
        for x in range(g.size[0]):
            v = px[x, y] / (TONE_STEPS - 1)
            op[x, y] = int(INK[0] + (PAPER[0] - INK[0]) * v)
    return out


def main():
    global Image
    try:
        from PIL import Image  # noqa: F401
    except ImportError:
        print("  Pillow is not installed.  python3 -m pip install pillow",
              file=sys.stderr)
        return 1

    if not os.path.isdir(SRC):
        print(f"  No source directory at {SRC}\n"
              "  Put the six originals there as plate-<n>.jpg and re-run.",
              file=sys.stderr)
        return 1

    total = 0
    for n in PLATES:
        path = os.path.join(SRC, f"plate-{n}.jpg")
        if not os.path.exists(path):
            print(f"  missing source: plate-{n}.jpg", file=sys.stderr)
            return 1

        plate = flatten(cover(Image.open(path).convert("RGB"), SQUARE, SQUARE))
        # 16 entries is generous for a five-tone image and costs almost nothing.
        plate = plate.convert("P", palette=Image.ADAPTIVE, colors=16)

        dest = os.path.join(OUT, f"plate-{n}.png")
        plate.save(dest, "PNG", optimize=True)
        size = os.path.getsize(dest)
        total += size
        print(f"  plate-{n}.png  {SQUARE}x{SQUARE}  {size/1024:>5.0f} KB")

    print(f"  {len(PLATES)} plates, {total/1024:.0f} KB total")
    return 0


if __name__ == "__main__":
    sys.exit(main())