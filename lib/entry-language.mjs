/**
 * ENTRY LANGUAGE
 * ---------------------------------------------------------------------------
 * Which language a reader is shown when they arrive at the site, before they
 * have clicked anything.
 *
 * This is the one decision that cannot be made at build time: the same URL is
 * opened from Shenzhen and from Berlin. It is made at the edge by
 * `worker/index.js` and, for local review, by `scripts/serve.js`. Both call the
 * pure functions below, so the rule can be tested without a server, a browser
 * or a Cloudflare account.
 *
 * THE RULE, IN ORDER
 *   1. An explicit choice wins. The language cookie is written only when a
 *      reader clicks the switch, and it is remembered for a year.
 *   2. A browser that asks for Chinese gets Chinese, wherever it is. The
 *      `Accept-Language` header is the reader's own statement of preference,
 *      which beats guessing from an address.
 *   3. Otherwise Greater China — mainland, Hong Kong, Macau, Taiwan — gets
 *      Chinese. A country code cannot tell a Chinese-reading household in
 *      Singapore from an English-reading one next door, so no other country is
 *      treated as Chinese by geography alone; those readers are reached by
 *      rule 2.
 *   4. Everyone else gets English.
 *
 * Only the entry page is ever redirected. A shared link to an essay or a
 * chapter is in the language the sender meant; quietly replacing it is not
 * hospitality, it is losing the page the reader followed. A click from inside
 * the site never redirects either, so the language switch cannot bounce a
 * reader back out of the language they just chose.
 *
 * WHY THE EDGE AND NOT A CLIENT SCRIPT
 *   The site already has two complete trees, so this adds no payload and no
 *   second copy of any page. The redirect happens before first paint, so no
 *   reader watches the wrong language flash and correct itself, and none of
 *   this depends on JavaScript. The switch control remains a link.
 *
 * PRIVACY
 *   The country is Cloudflare's read of the connection, held in memory for the
 *   length of one request. No IP address is stored or logged. The only cookie
 *   this site sets is the reader's own language choice.
 */

export const LANGUAGE_COOKIE = "takion-lang";

/** The paths that count as "arriving". Everything else is a page the reader
 *  navigated to deliberately, in the language it was written in. */
const ENTRY_PATHS = new Set(["/", "/index.html"]);

/** Where Chinese is the everyday reading language rather than a translation a
 *  reader opts into. Greater China only; see rule 3 above. */
const CHINESE_REGIONS = new Set(["CN", "HK", "MO", "TW"]);

/** The cookie's value, reduced to a language this site publishes, or null. */
function normaliseLanguage(value) {
  if (!value) return null;
  const tag = String(value).trim().toLowerCase();
  if (/^zh(?:-|$)/.test(tag)) return "zh";
  if (/^en(?:-|$)/.test(tag)) return "en";
  return null;
}

/** A two-letter country code, or "" when the edge did not supply one. */
function countryCode(country) {
  const code = String(country || "").trim().toUpperCase();
  return /^[A-Z]{2}$/.test(code) ? code : "";
}

/**
 * The reader's most preferred language among the two this site publishes.
 *
 * `Accept-Language` is a ranked list, not a single value: "en-US,en;q=0.9,
 * zh;q=0.8" is an English reader who can also read Chinese, while "zh-CN,zh;
 * q=0.9,en;q=0.8" is a Chinese one. Returning null for a list naming neither
 * language is what lets rule 3 act as a fallback rather than an override.
 */
export function preferredLanguage(acceptLanguage) {
  if (!acceptLanguage) return null;
  const ranked = [];
  acceptLanguage.split(",").forEach((entry, order) => {
    const [tag, ...parameters] = entry.trim().split(";");
    const language = normaliseLanguage(tag);
    if (!language) return;
    let quality = 1;
    for (const parameter of parameters) {
      const match = /^\s*q\s*=\s*([0-9.]+)\s*$/i.exec(parameter);
      if (match) quality = Number(match[1]);
    }
    /* A q of 0 means "not acceptable", not "least preferred". */
    if (!(quality > 0)) return;
    ranked.push({ language, quality, order });
  });
  ranked.sort((a, b) => b.quality - a.quality || a.order - b.order);
  return ranked.length ? ranked[0].language : null;
}

/** One cookie's value from a Cookie header, decoded. */
export function readCookie(header, name) {
  if (!header) return null;
  for (const part of header.split(";")) {
    const at = part.indexOf("=");
    if (at < 0) continue;
    if (part.slice(0, at).trim() !== name) continue;
    const value = part.slice(at + 1).trim();
    try {
      return decodeURIComponent(value);
    } catch {
      return value;
    }
  }
  return null;
}

/**
 * Did this navigation start inside the site?
 *
 * `Sec-Fetch-Site` is set by the browser and cannot be forged from script, so
 * it answers the question honestly when present. It is absent in older
 * browsers and in some non-browser clients; the Referer host is the fallback.
 * With neither signal the request is treated as a fresh arrival — the safe
 * reading, because a fresh arrival may be redirected while a click must not be.
 */
export function isInternalNavigation({ secFetchSite, referer, host }) {
  const site = String(secFetchSite || "").trim().toLowerCase();
  if (site === "same-origin" || site === "same-site") return true;
  if (site === "cross-site" || site === "none") return false;
  if (!referer) return false;
  try {
    const from = new URL(referer).host.toLowerCase();
    return Boolean(host) && from === String(host).trim().toLowerCase();
  } catch {
    return false;
  }
}

/**
 * The language this request should be answered in.
 *
 * Returns "zh" to send the reader to the Chinese entry page, "en" to serve the
 * English one, and null when the path is not an entry at all — the caller then
 * serves it untouched.
 */
export function chooseEntryLanguage({
  pathname,
  cookie,
  country,
  acceptLanguage,
  internal = false,
}) {
  if (!ENTRY_PATHS.has(pathname)) return null;
  if (internal) return "en";
  const remembered = normaliseLanguage(cookie);
  if (remembered) return remembered;
  if (preferredLanguage(acceptLanguage) === "zh") return "zh";
  return CHINESE_REGIONS.has(countryCode(country)) ? "zh" : "en";
}
