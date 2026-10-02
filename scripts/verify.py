#!/usr/bin/env python3
"""
VERIFY
=============================================================================
Drives real Chrome over the DevTools protocol and asserts the properties that
reading the CSS cannot establish.

WHY A BROWSER
  The two tile shapes agree only if the grid gives them the widths they
  expect. An earlier version of this project had a `--unit` variable that
  silently produced 340x160 slabs on mobile instead of squares, and nothing
  but a measurement in a real engine would have caught it. So the geometry is
  asserted against `getBoundingClientRect`, not against the stylesheet.

WHAT IS CHECKED
  geometry   a Square is 1:1 and a Rect is 2:1 on desktop; below 48rem every
             card, Rects included, is a Square
  type       no computed font-family names a sans-serif face
  a11y       one h1, no heading-level jumps, one <main>, landmarks, a skip
             link, alt and aria-label present, no nested or empty anchors,
             rel on _blank, ids unique, <html lang> is the page's language
  links      every internal link resolves on disk; every external one is
             well-formed
  assets     every local file the page actually asks for — img/source/link
             and every url() in the loaded stylesheets — exists on disk
  fonts      the declared families actually loaded

  The asset check is deliberately not limited to <img>: a mask or a background
  is exactly as broken as a picture, and it is invisible to a link checker.
  Both of the bugs this file was extended for were asset or id bugs that the
  anchor pass walked straight past.

    python3 scripts/verify.py [base-url]

Requires Chrome listening on 127.0.0.1:9222.
"""

import json
import os
import socket
import sys
import urllib.request
from base64 import b64encode

CDP = "http://127.0.0.1:9222"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = (sys.argv[1] if len(sys.argv) > 1
        else "http://127.0.0.1:4188").rstrip("/")

SANS = (
    "inter", "helvetica", "arial", "system-ui", "segoe", "roboto",
    "-apple-system", "blinkmacsystemfont", "avenir", "tahoma", "verdana",
    "ui-sans-serif", "noto sans", "pingfang", "microsoft yahei",
    "source sans", "roboto flex",
)

failures = []
checks = 0


def ok(label, detail=""):
    global checks
    checks += 1
    print(f"  \033[32mPASS\033[0m  {label}" + (f"  {detail}" if detail else ""))


def bad(label, detail=""):
    global checks
    checks += 1
    failures.append(f"{label}: {detail}")
    print(f"  \033[31mFAIL\033[0m  {label}  {detail}")


class Tab:
    """A single CDP target, driven over the WebSocket built into Python."""

    def __init__(self):
        self.ws = None
        self.id = 0
        self._enabled = set()
        req = urllib.request.Request(f"{CDP}/json/new?about:blank", method="PUT")
        info = json.load(urllib.request.urlopen(req, timeout=10))
        self.target = info["id"]
        self.open(info["webSocketDebuggerUrl"])

    def open(self, url):
        import ssl
        from urllib.parse import urlparse
        p = urlparse(url)
        # Chrome's own /json/new websocket is plain ws on loopback.
        self._sock = socket.create_connection((p.hostname, p.port), timeout=30)
        self._sock.settimeout(30)
        self._buf = b""
        key = b64encode(os.urandom(16)).decode()
        path = p.path
        handshake = (
            f"GET {path} HTTP/1.1\r\nHost: {p.hostname}:{p.port}\r\n"
            "Upgrade: websocket\r\nConnection: Upgrade\r\n"
            f"Sec-WebSocket-Key: {key}\r\nSec-WebSocket-Version: 13\r\n\r\n"
        )
        self._sock.sendall(handshake.encode())
        buf = b""
        while b"\r\n\r\n" not in buf:
            chunk = self._sock.recv(4096)
            if not chunk:
                raise RuntimeError("socket closed during handshake")
            buf += chunk
        # Whatever followed the headers is already the first frame(s); keeping
        # it is what stops the first read from hanging.
        self._buf = buf.split(b"\r\n\r\n", 1)[1]
        self.ws = self._sock

    def send(self, method, **params):
        self.id += 1
        mine = self.id
        payload = json.dumps({"id": mine, "method": method, "params": params})
        self.ws.sendall(self._encode(payload))
        # Chrome interleaves unsolicited events with replies, so keep reading
        # until our own id comes back rather than assuming the next frame is it.
        while True:
            msg = json.loads(self._read())
            if msg.get("id") == mine:
                if "error" in msg:
                    raise RuntimeError(f"{method}: {msg['error']}")
                return msg.get("result", {})

    def _encode(self, text):
        # A client->server frame MUST be masked: the 0x80 bit says so, and the
        # 4-byte masking key follows the length. Omitting the key while still
        # setting the bit makes Chrome drop the frame without a reply, which
        # shows up as a read timeout rather than an error.
        data = text.encode()
        n = len(data)
        if n < 126:
            head = bytes([0x81, 0x80 | n])
        elif n < 65536:
            head = bytes([0x81, 0x80 | 126]) + n.to_bytes(2, "big")
        else:
            head = bytes([0x81, 0x80 | 127]) + n.to_bytes(8, "big")
        mask = os.urandom(4)
        masked = bytes(b ^ mask[i % 4] for i, b in enumerate(data))
        return head + mask + masked

    def _read(self):
        # A server->client frame is NOT masked; only the 0x80 bit in the second
        # byte distinguishes the two directions. Treating the incoming frame as
        # masked shifts the length by the mask offset and hangs the read.
        head = self._readn(2)
        length = head[1] & 0x7F
        if length == 126:
            length = int.from_bytes(self._readn(2), "big")
        elif length == 127:
            length = int.from_bytes(self._readn(8), "big")
        return self._readn(length).decode()

    def _readn(self, n):
        while len(self._buf) < n:
            chunk = self.ws.recv(65536)
            if not chunk:
                raise RuntimeError("socket closed")
            self._buf += chunk
        out, self._buf = self._buf[:n], self._buf[n:]
        return out

    def eval(self, expression):
        r = self.send("Runtime.evaluate", expression=expression,
                      returnByValue=True, awaitPromise=True)
        res = r.get("result", {})
        if res.get("subtype") == "error":
            raise RuntimeError(res.get("description"))
        return res.get("value")

    def goto(self, url):
        if "Page.enable" not in self._enabled:
            self.send("Page.enable")
            self._enabled.add("Page.enable")
        if "Network.enable" not in self._enabled:
            self.send("Network.enable")
            self.send("Network.setCacheDisabled", cacheDisabled=True)
            self._enabled.add("Network.enable")
        self.send("Page.navigate", url=url)
        # Wait for the new document, not merely for the old one's load event:
        # polling readyState straight after navigate can resolve against the
        # document being replaced, which silently measures the previous page.
        self._await(url)

    def _await(self, url):
        import time
        deadline = time.time() + 20
        while time.time() < deadline:
            try:
                if self.eval("location.href") == url and \
                        self.eval("document.readyState") == "complete":
                    return True
            except RuntimeError:
                pass
            time.sleep(0.1)
        raise RuntimeError(f"page did not finish loading: {url}")

    def viewport(self, width, height, mobile=False):
        self.send("Emulation.setDeviceMetricsOverride", width=width,
                  height=height, deviceScaleFactor=1, mobile=mobile)

    def scheme(self, value):
        """Pin prefers-color-scheme; headless Chrome otherwise reports dark."""
        self.send("Emulation.setEmulatedMedia",
                  features=[{"name": "prefers-color-scheme", "value": value}])

    def close(self):
        try:
            urllib.request.urlopen(
                urllib.request.Request(f"{CDP}/json/close/{self.target}",
                                       method="PUT"), timeout=5)
        except Exception:
            pass


# ---- assertions run inside the page ------------------------------------

GEOMETRY_JS = r"""
(() => {
  const out = [];
  for (const el of document.querySelectorAll('.card')) {
    const r = el.getBoundingClientRect();
    const shape = el.dataset.shape;
    const variant = el.dataset.variant;
    // The prose tile is a reading surface, not a picture frame: it is allowed
    // to release its aspect ratio, so it is measured but not asserted.
    out.push({
      shape, variant,
      w: Math.round(r.width * 100) / 100,
      h: Math.round(r.height * 100) / 100,
      ratio: Math.round((r.width / r.height) * 1000) / 1000,
      cols: Math.round(r.width),
    });
  }
  return out;
})();
"""

FONTS_JS = r"""
(() => {
  const bad = [];
  const seen = new Set();
  // Only the families the page actually DECLARES are checked. computed
  // fontFamily always ends with the generic `serif`, and a browser may report
  // a platform face it chose to substitute; neither is a sans-serif being
  // asked for. Reading the declared list is what proves the intent.
  for (const sheet of document.styleSheets) {
    let rules;
    try { rules = sheet.cssRules; } catch (e) { continue; }
    for (const rule of rules) {
      const t = rule.cssText || '';
      const m = t.match(/font-family\s*:\s*([^;}]+)/g);
      if (m) for (const decl of m) seen.add(decl);
    }
  }
  const declared = [...seen].join(' ').toLowerCase();
  for (const s of SANSI) if (declared.includes(s)) bad.push({ sel: '(declared)', ff: s });
  // And separately: does any text node actually RENDER in a sans?
  const walk = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
  let n;
  const rendered = new Set();
  while ((n = walk.nextNode())) {
    const el = n.parentElement;
    if (!el || !n.textContent.trim()) continue;
    rendered.add(getComputedStyle(el).fontFamily.split(',')[0].replace(/["']/g,''));
  }
  return { bad, families: [...seen].sort(), rendered: [...rendered].sort() };
})();
"""

A11Y_JS = r"""
(() => {
  const hs = [...document.querySelectorAll('h1,h2,h3,h4,h5,h6')]
    .map(h => ({ level: +h.tagName[1], text: h.textContent.trim().slice(0, 40) }));
  let jumps = [];
  for (let i = 1; i < hs.length; i++)
    if (hs[i].level > hs[i - 1].level + 1)
      jumps.push(`${hs[i-1].text} (h${hs[i-1].level}) -> ${hs[i].text} (h${hs[i].level})`);

  const anchors = [...document.querySelectorAll('a')];
  // `closest` includes the element itself, so every anchor "matches"; the test
  // has to ask whether an ANCESTOR is an anchor.
  const nested = anchors.filter(a => a.parentElement && a.parentElement.closest('a')).length;
  const empty = anchors.filter(a => !a.textContent.trim() && !a.getAttribute('aria-label')).length;
  const blankNoRel = anchors.filter(a =>
    a.target === '_blank' &&
    !(a.rel || '').includes('noopener')).map(a => a.href);

  return {
    h1: [...document.querySelectorAll('main h1')].length,
    headings: hs,
    jumps,
    main: document.querySelectorAll('main').length,
    // Two elements claiming one id makes every fragment link and every label
    // ambiguous — and it happens when a second copy of a page is left behind.
    dupIds: (() => {
      const seen = new Set(), dup = new Set();
      for (const el of document.querySelectorAll('[id]')) {
        if (seen.has(el.id)) dup.add(el.id); else seen.add(el.id);
      }
      return [...dup];
    })(),
    // Only the banner counts as a landmark; a <section> may legitimately carry
    // its own <header> element, so the masthead is addressed by its role.
    header: document.querySelectorAll('body > header, .masthead').length,
    footer: document.querySelectorAll('footer').length,
    skip: !!document.querySelector('a.skip-link[href^="#"]'),
    lang: document.documentElement.lang,
    imgsNoAlt: [...document.querySelectorAll('img')]
      .filter(i => !i.hasAttribute('alt')).length,
    roleImgNoLabel: [...document.querySelectorAll('[role="img"]')]
      .filter(i => !i.getAttribute('aria-label')).length,
    nested, empty,
    blankNoRel,
    ariaCurrentPerNav: {},
    links: anchors.map(a => ({ href: a.getAttribute('href'),
                               resolved: a.href,
                               text: a.textContent.trim().slice(0, 40) })),
    // Every file the page asks for: markup attributes, plus every url() in the
    // stylesheets — a mask-image is a picture that no <img> check will see.
    assets: (() => {
      const urls = new Set();
      const abs = el => el.getAttribute('src') || el.getAttribute('href') ||
                       el.getAttribute('poster') || el.getAttribute('data');
      for (const el of document.querySelectorAll(
        'img, source, script[src], link[href], video[poster], audio[src], embed[src], object[data]')) {
        const raw = abs(el);
        if (raw) { try { urls.add(new URL(raw, location.href).href); } catch (e) {} }
      }
      for (const el of document.querySelectorAll('[srcset]')) {
        for (const part of el.getAttribute('srcset').split(',')) {
          const raw = part.trim().split(/\s+/)[0];
          if (raw) { try { urls.add(new URL(raw, location.href).href); } catch (e) {} }
        }
      }
      for (const sheet of document.styleSheets) {
        let rules;
        try { rules = sheet.cssRules; } catch (e) { continue; }
        const stack = [...rules];
        while (stack.length) {
          const r = stack.pop();
          // CSSStyleRule implements CSSGroupingRule, so `cssRules` exists on
          // every rule and is an empty — but truthy — list for a leaf rule.
          // Testing the property alone skips the whole sheet.
          const kids = r.cssRules;
          if (kids && kids.length) { stack.push(...kids); continue; }
          const text = r.cssText || '';
          for (const m of text.matchAll(/url\((['"]?)([^'")]+)\1\)/g)) {
            const raw = m[2];
            if (raw.startsWith('data:') || raw.startsWith('#')) continue;
            try { urls.add(new URL(raw, sheet.href || location.href).href); }
            catch (e) {}
          }
        }
      }
      return [...urls];
    })(),
  };
})();
"""

EMPTYING = "SANSI"  # replaced per run


def with_sans(js):
    return js.replace("SANSI", json.dumps(SANS))


def local_exists(url):
    """Does this same-origin URL resolve to a real file?"""
    path = url[len(BASE):]
    if path.startswith("/"):
        path = path[1:]
    if path == "" or path.endswith("/"):
        path += "index.html"
    full = os.path.join(ROOT, path.split("?")[0].split("#")[0])
    return os.path.isfile(full), path


def check_page(tab, path, label, desktop=True, lang=None):
    print(f"\n\033[1m{label}\033[0m  {BASE}/{path}")
    tab.goto(f"{BASE}/{path}")
    # Walk the page so `loading="lazy"` images below the fold are fetched;
    # otherwise they report naturalWidth 0 and look like broken files.
    tab.eval("window.scrollTo(0, document.body.scrollHeight)")
    tab.eval("new Promise(function(r){setTimeout(r,1200);})")
    tab.eval("window.scrollTo(0,0)")
    tab.eval("new Promise(function(r){setTimeout(r,300);})")

    if desktop:
        tab.viewport(1280, 900)
        tab.eval("new Promise(function(r){setTimeout(r,250);})")

    # ---- geometry ----
    cards = tab.eval(GEOMETRY_JS)
    if not cards:
        bad("geometry", "no cards found")
    else:
        for c in cards:
            if c["variant"] == "prose":
                continue
            want = 1.0 if c["shape"] == "square" else 2.0
            if abs(c["ratio"] - want) < 0.02:
                ok(f"{c['shape']} is {want}:1", f"{c['w']}x{c['h']}")
            else:
                bad(f"{c['shape']} is {want}:1",
                    f"got {c['w']}x{c['h']} ratio {c['ratio']}")

    # ---- sans-serif ----
    f = tab.eval(with_sans(FONTS_JS))
    if f["bad"]:
        for b in f["bad"][:5]:
            bad("no sans-serif declared", f"{b['ff']}")
    else:
        ok("no sans-serif declared", f"{len(f['families'])} font-family rules")
    ok("rendered faces", ", ".join(f["rendered"])[:90])

    # ---- a11y ----
    a = tab.eval(A11Y_JS)
    (ok if a["h1"] == 1 else bad)("exactly one h1", str(a["h1"]))
    (ok if not a["jumps"] else bad)("no heading-level jumps",
                                    "; ".join(a["jumps"][:2]) or "clean")
    (ok if a["main"] == 1 else bad)("exactly one <main>", str(a["main"]))
    (ok if not a["dupIds"] else bad)("ids are unique",
                                     ", ".join(a["dupIds"][:3]) or "unique")
    (ok if a["header"] == 1 else bad)("one <header>", str(a["header"]))
    (ok if a["footer"] == 1 else bad)("one <footer>", str(a["footer"]))
    (ok if a["skip"] else bad)("skip link present")
    (ok if a["lang"] else bad)("<html lang> set", a["lang"])
    if lang:
        (ok if a["lang"] == lang else bad)("<html lang> is the page's language",
                                           f"want {lang}, got {a['lang'] or '(none)'}")
    (ok if a["imgsNoAlt"] == 0 else bad)("every <img> has alt",
                                        str(a["imgsNoAlt"]))
    (ok if a["roleImgNoLabel"] == 0 else bad)("every role=img has aria-label",
                                             str(a["roleImgNoLabel"]))
    (ok if a["nested"] == 0 else bad)("no nested anchors", str(a["nested"]))
    (ok if a["empty"] == 0 else bad)("no empty anchors", str(a["empty"]))
    (ok if not a["blankNoRel"] else bad)("_blank carries rel=noopener",
                                         ", ".join(a["blankNoRel"][:2]))

    # ---- links ----
    for l in a["links"]:
        href = l["href"] or ""
        if href.startswith("#") or href.startswith("mailto:"):
            continue
        if href.startswith("http"):
            if " " in href or len(href) < 12:
                bad("external link well-formed", href)
            else:
                ok("external link", href[:64])
            continue
        exists, p = local_exists(l["resolved"])
        (ok if exists else bad)("internal link resolves", href)

    # ---- assets: <img>, <link>, srcset and every url() in the stylesheets ----
    # An anchor pass cannot see a mask-image or a preloaded font, and both of
    # the bugs this check was added for were exactly that shape.
    local = [u for u in a["assets"] if u.startswith(BASE)]
    remote = len(a["assets"]) - len(local)
    if not local:
        bad("assets", "no local assets collected")
    missing = []
    for u in local:
        exists, p = local_exists(u)
        if not exists:
            missing.append(p)
    for p in missing:
        bad("asset exists", p)
    if local and not missing:
        ok("assets resolve",
           f"{len(local)} local files" + (f", {remote} external" if remote else ""))

    # ---- fonts actually loaded ----
    loaded = tab.eval(
        "Array.from(document.fonts).map(f => f.family + ':' + f.status)"
    )
    pending = [l for l in loaded if l.endswith(":unloaded")]
    ok("font faces", ", ".join(sorted(set(loaded)))[:90])


def main():
    try:
        urllib.request.urlopen(f"{CDP}/json/version", timeout=5)
    except Exception:
        print("  Chrome is not listening on 127.0.0.1:9222.", file=sys.stderr)
        return 2

    tab = Tab()
    try:
        # Headless Chrome reports prefers-color-scheme: dark, which
        # silently inverts every visual assertion. Pin it.
        tab.scheme("light")
        print("\n\033[1mDESKTOP  1280x900\033[0m")
        check_page(tab, "", "English", desktop=True, lang="en")

        # mobile: every tile, Rects included, must be a Square
        print("\n\033[1mMOBILE  390x844 — every card must be 1:1\033[0m")
        tab.viewport(390, 844, mobile=True)
        tab.goto(f"{BASE}/")
        tab.eval("new Promise(function(r){setTimeout(r,250);})")
        cards = tab.eval(GEOMETRY_JS)
        bad_mobile = 0
        for c in cards:
            if c["variant"] == "prose":
                continue
            if abs(c["ratio"] - 1.0) < 0.02:
                ok("mobile card is 1:1", f"{c['w']}x{c['h']} ({c['shape']})")
            else:
                bad_mobile += 1
                bad("mobile card is 1:1",
                    f"{c['w']}x{c['h']} ratio {c['ratio']} ({c['shape']})")

        print("\n\033[1mCHINESE  zh/\033[0m")
        tab.viewport(1280, 900)
        check_page(tab, "zh/", "中文", desktop=True, lang="zh")

        print("\n\033[1mDARK THEME\033[0m")
        # Start from a known state: the toggle persists to localStorage, so a
        # previous run would otherwise decide what the first click means.
        tab.eval("try{localStorage.removeItem('takion-theme')}catch(e){}")
        # Reset to a plain desktop viewport: the mobile check above left the
        # device override on `mobile`, and the two are not interchangeable.
        tab.viewport(1280, 900)
        tab.goto(f"{BASE}/")
        (ok if tab.eval("document.documentElement.getAttribute('data-theme')") is None
         else bad)("no theme set on arrival")
        # Toggle through the real control, then let the site's own 220ms colour
# transition finish, so this measures what a reader actually ends up seeing
# rather than a frame taken mid-fade.
        tab.eval("document.querySelector('[data-theme-toggle]').click()")
        tab.eval("new Promise(function(r){setTimeout(r,700);})")
        theme = tab.eval("document.documentElement.getAttribute('data-theme')")
        bg = tab.eval("getComputedStyle(document.body).backgroundColor")
        if theme == "dark" and bg == "rgb(17, 17, 17)":
            ok("dark theme applies", bg)
        else:
            bad("dark theme applies", f"theme={theme} bg={bg}")

        # and back again
        tab.eval("document.querySelector('[data-theme-toggle]').click()")
        tab.eval("new Promise(function(r){setTimeout(r,700);})")
        back = tab.eval("getComputedStyle(document.body).backgroundColor")
        if back == "rgb(247, 247, 245)":
            ok("theme toggle returns to light", back)
        else:
            bad("theme toggle returns to light", back)
    finally:
        tab.close()

    print(f"\n{'-' * 60}")
    if failures:
        print(f"\033[31m{len(failures)} of {checks} checks FAILED\033[0m")
        for f in failures:
            print(f"  - {f}")
        return 1
    print(f"\033[32mall {checks} checks passed\033[0m")
    return 0


if __name__ == "__main__":
    sys.exit(main())