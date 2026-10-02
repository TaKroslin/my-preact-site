#!/usr/bin/env python3
"""
ASSEMBLE THE STYLESHEET
=============================================================================
The CSS is authored in ordered layers and concatenated into a single file, the
same contract takion-blog uses (see its lib/styles.js). Order matters — tokens
define variables, base consumes them — so the layer order is declared here
rather than implied by filenames.

There is no preprocessor, no minifier and no framework. The output is the
source, which makes it trivially auditable.

This is a convenience, not a build step: css/site.css is committed and the page
works whether or not it has ever been run. Re-run it after editing any layer.
"""

import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CSS_DIR = os.path.join(ROOT, "css")
OUT = os.path.join(CSS_DIR, "site.css")

# Layer order is the cascade contract. Do not reorder without reason.
LAYERS = [
    "tokens.css",
    "fonts.css",
    "base.css",
    "grid.css",
    "cards.css",
    "chrome.css",
    "motion.css",
]

RULE = "─" * 68


def main():
    parts = []

    for layer in LAYERS:
        path = os.path.join(CSS_DIR, layer)
        if not os.path.exists(path):
            print(f"  missing layer: {layer}", file=sys.stderr)
            return 1
        with open(path, encoding="utf8") as fh:
            css = fh.read().strip()
        parts.append(f"/* {RULE}\n   {layer}\n   {RULE} */\n\n{css}\n")

    banner = (
        "/*! Takion — a personal profile.\n"
        " *   Authored in layers; assembled into this single file.\n"
        " *   No preprocessor, no framework, no reset from elsewhere. */\n\n"
    )

    with open(OUT, "w", encoding="utf8") as fh:
        fh.write(banner + "\n".join(parts))

    size = os.path.getsize(OUT)
    print(f"  site.css: {len(LAYERS)} layers -> {size / 1024:.0f} KB")
    return 0


if __name__ == "__main__":
    sys.exit(main())