#!/usr/bin/env python3
"""
CJK SUBSET
=============================================================================
Builds `fonts/noto-serif-sc-subset.woff2` — a Chinese serif containing exactly
the glyphs this site actually uses.

WHY THIS EXISTS
  A full Simplified-Chinese serif is about 1.4 MB compressed. For a personal
  page with a few hundred Chinese characters that is an absurd download, and
  the usual alternative — shipping the font split into ~100 unicode-range
  chunks and letting the browser pick — still costs several hundred kilobytes
  and 100 extra requests.

  This site knows its own text, so it can ship precisely the glyphs it needs.
  The result is a few tens of kilobytes in one file.

WHEN TO RUN IT
  After adding or changing any Chinese text. It is deliberately NOT part of
  any build: the page has no build step. Missing glyphs degrade gracefully —
  they fall through to a locally installed CJK serif — so forgetting to re-run
  it is a missed optimisation, never a broken page.

    python3 scripts/subset-cjk.py

SOURCE
  Put a full Noto Serif SC (or Source Han Serif SC) woff2/otf/ttf at
  `.fonts-src/noto-serif-sc-400.woff2`. Get it from
  https://github.com/notofonts/noto-cjk (SIL Open Font License 1.1).
"""

import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SOURCE_CANDIDATES = [
    os.path.join(ROOT, ".fonts-src", "noto-serif-sc-400.woff2"),
    os.path.join(ROOT, ".fonts-src", "noto-serif-sc-400.otf"),
    os.path.join(ROOT, ".fonts-src", "noto-serif-sc-400.ttf"),
]
OUTPUT = os.path.join(ROOT, "fonts", "noto-serif-sc-subset.woff2")

# Everything this site types, not just the HTML: a Chinese word can hide in a
# comment or a selector, and the comment would break silently.
SCAN = ["zh", "css"]
EXTS = (".html", ".css")

# Characters that must always be present, beyond whatever the content uses:
# punctuation, the CJK comma and full stop, quotes, the em dash, and the
# middle dot used in metadata lines.
ALWAYS = (
    "，。、；：？！「」『』（）《》〈〉【】…—·～"
    "·／×“”‘’　"
    "０１２３４５６７８９"
)

CJK = re.compile(r"[\u3000-\u303f\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff\uff00-\uffef]")


def collect_glyphs():
    chars = set(ALWAYS)
    for folder in SCAN:
        base = os.path.join(ROOT, folder)
        if not os.path.isdir(base):
            continue
        for dirpath, _dirs, files in os.walk(base):
            for name in files:
                if not name.endswith(EXTS):
                    continue
                path = os.path.join(dirpath, name)
                try:
                    text = open(path, encoding="utf8").read()
                except (UnicodeDecodeError, OSError):
                    continue
                chars.update(c for c in text if CJK.match(c))
    return chars


def find_source():
    for path in SOURCE_CANDIDATES:
        if os.path.exists(path):
            return path
    return None


def verify_coverage(wanted):
    """Characters we asked for that the produced font does not actually hold."""
    from fontTools.ttLib import TTFont

    font = TTFont(OUTPUT)
    covered = set()
    for table in font["cmap"].tables:
        covered |= set(table.cmap.keys())
    return sorted(c for c in wanted if ord(c) not in covered)


VENV_PY = os.path.join(ROOT, ".cjk-venv", "bin", "python")


def _can(python):
    """Whether this interpreter can read and write woff2 at all."""
    try:
        probe = subprocess.run([python, "-c", "import fontTools, brotli"], capture_output=True)
    except OSError:
        return False
    return probe.returncode == 0


def ensure_python():
    """Run under an interpreter that has both fontTools and brotli.

    A system fontTools regularly arrives without brotli, and the failure is not
    where you would look for it: the glyph scan succeeds, the subsetter dies on
    the first woff2 it opens, and `verify_coverage` would die again in this
    process. Re-execing is cheaper than working around both.
    """
    if _can(sys.executable):
        return True
    if os.path.exists(VENV_PY) and _can(VENV_PY):
        os.execv(VENV_PY, [VENV_PY, os.path.abspath(__file__), *sys.argv[1:]])
    return False


def main():
    if not ensure_python():
        print(
            "  No interpreter here has both fontTools and brotli.\n"
            "  Create the project venv:\n"
            "    python3 -m venv .cjk-venv\n"
            "    .cjk-venv/bin/pip install fonttools brotli\n"
            "  The page still works without this step — Chinese falls back to a\n"
            "  locally installed CJK serif.",
            file=sys.stderr,
        )
        return 1

    source = find_source()
    if not source:
        print(
            "  No source font found.\n"
            "  Place a full Noto Serif SC at .fonts-src/noto-serif-sc-400.woff2\n"
            "  (https://github.com/notofonts/noto-cjk, OFL-1.1) and re-run.",
            file=sys.stderr,
        )
        return 1

    glyphs = collect_glyphs()
    text = "".join(sorted(glyphs))
    print(f"  scanning {', '.join(SCAN)}")
    print(f"    {len(glyphs)} distinct CJK characters")

    tmp = os.path.join(ROOT, ".fonts-src", "subset-text.txt")
    os.makedirs(os.path.dirname(tmp), exist_ok=True)
    with open(tmp, "w", encoding="utf8") as fh:
        fh.write(text)

    os.makedirs(os.path.dirname(OUTPUT), exist_ok=True)
    cmd = [
        sys.executable, "-m", "fontTools.subset", source,
        f"--text-file={tmp}",
        "--flavor=woff2",
        "--layout-features=*",
        "--no-hinting",
        "--desubroutinize",
        f"--output-file={OUTPUT}",
    ]
    subprocess.run(cmd, check=True)

    before, after = os.path.getsize(source), os.path.getsize(OUTPUT)
    print(f"    {before/1024:.0f} KB -> {after/1024:.0f} KB")

    # The fontTools command exits 0 on a subset it could not fully cut, so the
    # only trustworthy check is to read the result back and compare it to the
    # characters we asked for.
    missing = verify_coverage(glyphs)
    if missing:
        print(f"  INCOMPLETE: {len(missing)} character(s) are not in the subset:", file=sys.stderr)
        print(f"    {''.join(missing)}", file=sys.stderr)
        return 1

    print("    every character used by this page is present")
    return 0


if __name__ == "__main__":
    sys.exit(main())