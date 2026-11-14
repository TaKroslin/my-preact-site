# Takion — profile

A personal profile page. Static HTML, no build step, no framework, no
dependencies. Open `index.html` and it works.

It shares the design system of the sibling blog project
(`takion-blog`): the same tokens, the same two tile shapes, the same all-serif
typography, the same tone-and-hairline separation. What changed is the content —
this is the profile page, not the publication.

---

## Layout

```
index.html            English, the root of the site
zh/index.html         Chinese, a parallel tree at the same geometry
css/                  authored in ordered layers
  tokens.css          every raw value in the system, declared once
  fonts.css           the @font-face declarations and the Chinese treatment
  base.css            reset, document, the two typographic voices
  grid.css            the mosaic: two columns, no gap
  cards.css           one tile, two shapes, several interiors
  chrome.css          masthead, language and theme controls, footer
  motion.css          what moves, and what does not
  site.css            the seven layers concatenated — this is what loads
fonts/                4 files, ~200 KB
media/                the portrait, the mark, the favicon, six plates, the tool marks
lib/                  the pure entry-language rule, shared by the Worker and the tests
worker/               the edge Worker: the entry redirect, then the assets
tests/                `node:test` checks for the entry rule
scripts/              maintenance scripts; nothing here runs in the browser
wrangler.jsonc        Worker + static-assets deployment config
.assetsignore         keeps working files out of the public asset tree
.fonts-src/           the 1.4 MB source CJK font and the character list
.plates-src/          the six source photographs
```

`css/site.css` is committed, so the page is complete as checked out. The layer
files are the source of truth; re-run the assembler after editing one.

---

## Commands

```bash
python3 scripts/build-css.py     # concatenate css/*.css -> css/site.css
python3 scripts/make-plates.py   # regenerate the six photographic plates
python3 scripts/subset-cjk.py    # regenerate the Chinese font subset
python3 scripts/verify.py        # drive real Chrome and assert the contract
node --test tests/entry-language.test.mjs  # the entry rule, no server
npx wrangler dev                 # serve the real assets with the edge redirect
```

None of these are required to view or deploy the page. `build-css.py` exists
because the CSS is authored in layers, `make-plates.py` because the plate
grade is part of the design, `subset-cjk.py` because the Chinese font is cut
down to the characters actually used, and `verify.py` because the geometry cannot
be checked by reading the stylesheet.

`verify.py` needs Chrome listening on `127.0.0.1:9222`:

```bash
"/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" \
  --remote-debugging-port=9222 --user-data-dir=/tmp/cdp-profile --headless=new
python3 -m http.server 4188 --bind 127.0.0.1 &
python3 scripts/verify.py http://127.0.0.1:4188
```

It asserts, in a real engine:

- **geometry** — a Square is 1:1 and a Rect is 2:1 on desktop; below 48rem
  every tile, Rects included, becomes a Square rather than a squeezed sliver
- **type** — no `font-family` in the stylesheet names a sans-serif face
- **a11y** — one `h1`, no heading-level jumps, exactly one `<main>`, the
  landmarks, a skip link, `alt` and `aria-label` present, no nested or empty
  anchors, `rel` on every `_blank`, no two elements sharing an `id`,
  `<html lang>` equal to the language the page is in
- **links** — every internal link resolves to a file that exists
- **assets** — every file the page actually asks for exists: `<img>`, `<srcset>`,
  `<link>`, and every `url()` in the loaded stylesheets, so a mask or a
  background is checked as strictly as a picture
- **fonts** — the declared families actually load
- **theme** — the toggle reaches dark and comes back

The asset and id checks exist because the anchor pass walked straight past two
real bugs: a portrait and a mark that referenced files the repository does not
have, and a second, unreachable `<main>` that gave the page two `id="main"`.

### The font subset

A full Simplified-Chinese serif is about 1.4 MB. This page uses 475 distinct
characters, so the subset is 77 KB. Anything outside it falls through to a
locally installed CJK serif, which degrades gracefully — the page never breaks,
it only gets heavier.

To rebuild it, put a full Noto Serif SC at
`.fonts-src/noto-serif-sc-400.woff2` ([OFL-1.1](https://github.com/notofonts/noto-cjk))
and run the script with an interpreter that has `fontTools` and `brotli`. The
script reads the produced font back and fails loudly if a character is missing,
because `fontTools` itself exits 0 on a subset it could not fully cut.

---

## Language on arrival

The entry page answers in the visitor's language, at the edge, before first
paint. `lib/entry-language.mjs` is the whole rule, in order:

1. An explicit choice wins. The `takion-lang` cookie is written only when a
   reader clicks the switch, and it lasts a year.
2. A browser that asks for Chinese (`Accept-Language`) gets Chinese, wherever
   it is.
3. Otherwise Greater China — CN, HK, MO, TW — gets `/zh/`.
4. Everyone else gets `/`.

Only `/` and `/index.html` are redirected. A deep link is served in the language
it was written in, and a same-origin click is never redirected, so the switch
cannot bounce a reader back into the language they just left. The redirect is a
302 with `cache-control: no-store`, so a shared cache cannot hand one region's
answer to another.

`worker/index.mjs` is the HTTP shape around that rule. `wrangler.jsonc` points
it at the repository root, runs it first for the two entry paths, and leaves
everything else asset-first. `node --test tests/entry-language.test.mjs` covers
the rule and the Worker without a server or a Cloudflare account; `npx wrangler
dev` is the same Worker locally.

The project must deploy as a **Worker with static assets** (`npx wrangler
deploy`). A static-assets-only project has nowhere to run the decision, and the
entry page would stay English for everyone.

---

## Rules this page follows

These are constraints, not preferences.

1. **Two shapes only.** 1:1 and 2:1. No third shape, for anything.
2. **No gap, no border, no radius.** Tiles touch. Separation comes from tone,
   and from a hairline inset from the tile edge that appears only on hover or
   focus. At rest the page is one continuous sheet.
3. **No sans-serif anywhere.** Interface, labels, code — all serif. Hierarchy
   comes from size, weight and letter-spacing. `verify.py` fails the page if a
   sans-serif appears in a `font-family`.
4. **One tile component.** Interiors vary by variant; geometry never does.
5. **Only tiles that navigate react to the pointer.** A tile that goes nowhere
   does not lift, scale, or show a hairline.
6. **Tokens are the only place a raw value appears.** Everything else is
   `var(--token)`.
7. **Chinese is set as a typeface, not transliterated.** Tracking reverts,
   uppercase is disabled, leading opens to 1.85, and sizes step down.

---

## Content

Everything on this page was already public: it comes from the owner's own
published profiles and from `takion-blog`'s content files. No third-party
information is published here, and nothing is added that was not already
public somewhere.

| Tile | Source |
|---|---|
| Portrait | `takion-blog/public/media/takion-portrait.png`, copied byte for byte |
| Opening, About | `takion-blog/content/items/about.js` |
| Details, Interests | this project's previous profile page |
| Selected work | `takion-blog/content/items/projects.js` |
| Writing | `takion-blog/content/items/writing.js` |
| Toolkit | the owner's toolset, with the vendors' official marks |
| Now, Elsewhere | `takion-blog/content/items/about.js` |
| Chinese | `takion-blog/content/i18n/zh.js` |

The portrait is the blog's own file, not a crop of it: 820×820, head and
shoulders, and the mask geometry (`88%`, `center 42%`) is the blog's too, so
the drawing lands the same way on both sites. It is painted through a mask with
`currentColor` rather than placed as an `<img>` — one asset, correct in both
themes, no second file to keep in sync.

The six plates were supplied by the owner for this page, in the order the page
shows them: summer, music, creation, discovery, signal, beyond. They are
black-and-white square photographs, graded and delivered at 1400 px WebP — see
`scripts/make-plates.py`. They replaced the placeholder architecture studies,
which were stand-ins: the layout needs picture tiles to work, and the plates now
carry the same themes as the prose around them.

Two URLs in the original source were placeholders that would not have
resolved. They are fixed here:

- GitHub is `github.com/TaKroslin` — `Takion-Kroslin` does not exist.
- The blog is `space.tachino.top` — `blog.tachino.top` does not resolve.

The Bilibili UID is `3511508441`, confirmed by the owner.

---

## Why the tiles are full

An earlier version of this page stacked each list at the top of a 600px square,
which left roughly 90% of every text tile blank — it read as a grid of empty
boxes. Two things fixed it, and both are structural rather than cosmetic:

- **Rows grow to fill the tile.** `.card__list-row` is `flex: 1 1 auto`, so five
  rows fill a tile exactly as well as eight do. Rows now occupy 68–78% of tile
  height instead of clustering in the top third.
- **Every text tile is paired with a picture tile.** The mosaic alternates, so
  no row is two walls of type.

That is also why the page carries six plates rather than none.

The plates alternate sides: I, III and V sit in the right column, II, IV and VI
in the left, with each partner text tile pinned opposite. Only the column is
declared; the row still comes from the flow, so the mosaic stays gapless. Below
the breakpoint the pins are inert, and the single column keeps text and picture
alternating instead of stacking two photographs together.

The About tile is the one full-width reading surface. Above the mosaic
breakpoint its prose balances into two measured columns, so the wide tile is
filled edge to edge instead of leaving half of it blank; below the breakpoint it
returns to one column, because two narrow strips are worse than one comfortable
measure.

The Toolkit's two lists are the official marks of the tools, stored under
`media/tools/`: eleven development marks and eight creative ones. At rest each
mark is reduced to greyscale; in dark theme the greyscale is inverted, because a
navy Adobe tile on near-black paper would otherwise disappear. Under the pointer
a little of the brand colour comes back (38% of the way), enough to recognise the
tool without turning the wall into a colour chart. The tool names are not
printed: they live in `alt` and `title`, so the tile is a wall of marks for the
eye and a labelled list for a screen reader. No icon font, no third-party script.
The marks remain the trademarks of their owners and are used only to identify
the tools; sources are Devicon (MIT), Wikimedia Commons, and the DeepSeek Harness
and Codex app bundles.

---

## JavaScript

Three things, and nothing else: the theme toggle, the auto-hiding masthead, and
the language switch. The switch is the blog's, ported whole: on the way out the
page takes its own text apart into glyphs, blurs, and only then navigates; on
arrival it reassembles the text in the other language. It runs on real text
nodes, so links and structure survive, and with JavaScript off the switch is
still an ordinary link. On the way out it also writes the one cookie the site
sets, `takion-lang`, so the entry rule remembers the reader's choice for a year. The mobile menu still opens because it is a `<details>`
element, so the page is complete and readable either way.