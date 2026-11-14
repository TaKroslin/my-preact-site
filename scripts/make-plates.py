#!/usr/bin/env python3
"""
PLATES
=============================================================================
Turns the six source photographs into the square, full-bleed plates the page
uses.

WHY THIS EXISTS AS A SCRIPT
  The treatment is the design, not a one-off edit: a black-and-white print
  mapped gently onto the site's paper, with the whole frame kept. Keeping it
  here means the plates can be regenerated if a source is replaced, and that
  the page's look is documented rather than locked inside six binaries.

THE TREATMENT
  1. cover-crop to 1:1, so nothing is letterboxed or squashed
  2. auto-level against the print's own black and white points
  3. a gentle S-curve, so the ink reads as ink without crushing the shadow
  4. resample to PLATE_PX, the size the tiles actually ask for

  The previous plates were posterised duotones because they were stand-ins.
  These are photographs, so the treatment keeps the tones: a palette PNG would
  either flatten them or grow enormously. WebP at quality 82 carries the grain
  at roughly a third of the PNG size and less than two thirds of the JPEG.

    python3 scripts/make-plates.py

SOURCE
  Put the six originals in `.plates-src/` named after their plate — `summer.jpg`,
  `music.jpg`, `creation.jpg`, `discovery.jpg`, `signal.jpg`, `beyond.jpg`.
  `.jpg`, `.jpeg` and `.png` are all accepted. The sources and this script's
  intermediates are not committed; only the six `.webp` files in `media/` are.
"""

import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, ".plates-src")
OUT = os.path.join(ROOT, "media")

# The six plates, in the order they appear on the page.
PLATES = ["summer", "music", "creation", "discovery", "signal", "beyond"]

# The plate's delivered edge, in pixels. The widest tile is about 690 CSS px;
# 1400 keeps it sharp on a 2x display without shipping a camera original.
PLATE_PX = 1400

# A slight contrast lift around mid-grey. The photographs are already
# black-and-white prints; this only stops them reading greyer than the type.
CONTRAST = 1.08
LEVEL_CUTOFF = 0.4

WEBP_QUALITY = 82


def pillow():
    try:
        from PIL import Image, ImageOps
    except ImportError:
        print("  Pillow is not installed.  python3 -m pip install pillow",
              file=sys.stderr)
        return None
    return Image, ImageOps


def source_for(name):
    for ext in (".jpg", ".jpeg", ".png"):
        path = os.path.join(SRC, name + ext)
        if os.path.exists(path):
            return path
    return None


def cover(im, Image, w, h):
    """Crop to the target box the way `object-fit: cover` would."""
    r = max(w / im.width, h / im.height)
    im = im.resize(
        (max(1, int(im.width * r)), max(1, int(im.height * r))),
        Image.LANCZOS,
    )
    left = (im.width - w) // 2
    top = (im.height - h) // 2
    return im.crop((left, top, left + w, top + h))


def grade(im, ImageOps):
    grey = ImageOps.autocontrast(im.convert("L"), cutoff=LEVEL_CUTOFF)
    lut = []
    for value in range(256):
        lifted = (value - 128) * CONTRAST + 128
        lut.append(max(0, min(255, int(round(lifted)))))
    return grey.point(lut)


def main():
    lib = pillow()
    if lib is None:
        return 1
    Image, ImageOps = lib

    if not os.path.isdir(SRC):
        print(f"  No source directory at {SRC}\n"
              "  Put the six originals there named after their plate and re-run.",
              file=sys.stderr)
        return 1

    missing = [name for name in PLATES if source_for(name) is None]
    if missing:
        print("  missing source: " + ", ".join(missing), file=sys.stderr)
        return 1

    total = 0
    for name in PLATES:
        plate = grade(
            cover(Image.open(source_for(name)).convert("RGB"), Image, PLATE_PX, PLATE_PX),
            ImageOps,
        )
        dest = os.path.join(OUT, f"plate-{name}.webp")
        plate.save(dest, "WEBP", quality=WEBP_QUALITY, method=6)
        size = os.path.getsize(dest)
        total += size
        print(f"  plate-{name}.webp  {PLATE_PX}x{PLATE_PX}  {size/1024:>5.0f} KB")

    print(f"  {len(PLATES)} plates, {total/1024:.0f} KB total")
    return 0


if __name__ == "__main__":
    sys.exit(main())
