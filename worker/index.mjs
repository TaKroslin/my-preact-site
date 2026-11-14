/**
 * THE EDGE
 * ---------------------------------------------------------------------------
 * A Worker that does one thing: when someone arrives at the entry page, it may
 * answer with the Chinese entry page instead of the English one. Every other
 * request is handed straight to the static assets the build wrote.
 *
 * The rule lives in `lib/entry-language.mjs`; this file is only the HTTP shape
 * around it.
 *
 * Why a Worker at all: the site is a pair of static trees, and a country is not
 * known until a request exists. Static assets alone cannot vary a response by
 * region. This is the smallest piece of server the decision needs — no page is
 * rendered here, no content is stored, and the assets are untouched.
 *
 * Deployment: `wrangler.jsonc` runs this script first for the two entry paths,
 * then falls back to asset-first routing, so CSS, fonts and images are served
 * exactly as before. The assets are the repository root, minus `.assetsignore`.
 */

import {
  chooseEntryLanguage,
  isInternalNavigation,
  readCookie,
  LANGUAGE_COOKIE,
} from "../lib/entry-language.mjs";

export default {
  async fetch(request, env) {
    const url = new URL(request.url);

    if (request.method === "GET" || request.method === "HEAD") {
      const language = chooseEntryLanguage({
        pathname: url.pathname,
        cookie: readCookie(request.headers.get("cookie"), LANGUAGE_COOKIE),
        country: countryOf(request),
        acceptLanguage: request.headers.get("accept-language"),
        internal: isInternalNavigation({
          secFetchSite: request.headers.get("sec-fetch-site"),
          referer: request.headers.get("referer"),
          host: url.host,
        }),
      });

      if (language === "zh") {
        /* 302, not 301: the answer is about this reader today, not about the
           URL. `no-store` keeps a shared cache from handing one region's
           answer to another. The language switch on the page is what makes
           this decision permanent for the reader. */
        return new Response(null, {
          status: 302,
          headers: {
            location: `/zh/${url.search}`,
            "cache-control": "no-store",
          },
        });
      }
    }

    return serveAsset(request, env);
  },
};

function countryOf(request) {
  /* `request.cf` is Cloudflare's own read of the connection. The header is the
     fallback for `wrangler dev` and for any host that provides the same
     metadata without the `cf` object. */
  return request.cf?.country || request.headers.get("cf-ipcountry") || "";
}

function serveAsset(request, env) {
  if (!env.ASSETS) {
    /* Without the binding this Worker could only answer with an exception.
       Name the misconfiguration instead of making it look like an outage. */
    return new Response("Static assets are not bound to this Worker.\n", {
      status: 500,
      headers: { "content-type": "text/plain; charset=utf-8" },
    });
  }
  return env.ASSETS.fetch(request);
}
