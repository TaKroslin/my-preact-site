/**
 * THE ENTRY RULE, TESTED WITHOUT A SERVER
 * `lib/entry-language.mjs` is the only place that decides which language an
 * arrival is answered in, and `worker/index.mjs` is the only place that turns
 * that decision into a response. Both are plain functions here: a request
 * object and a fake asset binding are enough to assert the whole contract,
 * including the redirect that production must emit.
 */

import test from "node:test";
import assert from "node:assert/strict";

import {
  chooseEntryLanguage,
  preferredLanguage,
  readCookie,
  isInternalNavigation,
} from "../lib/entry-language.mjs";
import worker from "../worker/index.mjs";

const decide = (overrides = {}) =>
  chooseEntryLanguage({
    pathname: "/",
    cookie: null,
    country: "",
    acceptLanguage: "",
    internal: false,
    ...overrides,
  });

/* ---------------------------------------------------------------------------
   THE RULE
   --------------------------------------------------------------------------- */

test("a browser that asks for Chinese gets Chinese wherever it is", () => {
  assert.equal(decide({ country: "US", acceptLanguage: "zh-CN,zh;q=0.9,en;q=0.8" }), "zh");
  assert.equal(decide({ country: "DE", acceptLanguage: "zh-Hant-TW" }), "zh");
});

test("Greater China gets Chinese even when the browser asks for English", () => {
  for (const country of ["CN", "HK", "MO", "TW"]) {
    assert.equal(decide({ country, acceptLanguage: "en-US,en;q=0.9" }), "zh", country);
  }
});

test("everywhere else gets English", () => {
  for (const country of ["US", "GB", "JP", "SG", "MY", "FR", "AU"]) {
    assert.equal(decide({ country, acceptLanguage: "en-US,en;q=0.9" }), "en", country);
  }
});

test("a browser that names neither language falls back to the region", () => {
  assert.equal(decide({ country: "CN", acceptLanguage: "fr-FR,fr;q=0.9" }), "zh");
  assert.equal(decide({ country: "FR", acceptLanguage: "fr-FR,fr;q=0.9" }), "en");
});

test("an explicit choice beats both region and browser language", () => {
  assert.equal(decide({ cookie: "en", country: "CN", acceptLanguage: "zh-CN" }), "en");
  assert.equal(decide({ cookie: "zh", country: "US", acceptLanguage: "en-US" }), "zh");
  /* A cookie value with a region is still the same choice. */
  assert.equal(decide({ cookie: "zh-CN", country: "US", acceptLanguage: "en-US" }), "zh");
  assert.equal(decide({ cookie: "fr", country: "CN", acceptLanguage: "" }), "zh");
});

test("a click from inside the site is never redirected", () => {
  /* The language switch is a link. If the reader on /zh/ follows it, the
     request for / arrives with the Chinese cookie still set; redirecting would
     bounce them straight back into the language they just left. */
  assert.equal(
    decide({ internal: true, cookie: "zh", country: "CN", acceptLanguage: "zh-CN" }),
    "en"
  );
  assert.equal(decide({ internal: true, country: "CN", acceptLanguage: "zh-CN" }), "en");
});

test("only the entry page is an entry", () => {
  for (const pathname of ["/zh/", "/zh/", "/about/", "/index", "/zh/index.html", ""]) {
    assert.equal(decide({ pathname, country: "CN", acceptLanguage: "zh-CN" }), null, pathname);
  }
  assert.equal(decide({ pathname: "/index.html", country: "US" }), "en");
});

test("country codes are read case-insensitively", () => {
  assert.equal(decide({ country: "cn", acceptLanguage: "en" }), "zh");
  assert.equal(decide({ country: "", acceptLanguage: "en" }), "en");
  assert.equal(decide({ country: "XX", acceptLanguage: "en" }), "en");
});

/* ---------------------------------------------------------------------------
   HEADERS
   --------------------------------------------------------------------------- */

test("Accept-Language is a ranked list, not a single value", () => {
  assert.equal(preferredLanguage("zh-CN,zh;q=0.9,en;q=0.8"), "zh");
  assert.equal(preferredLanguage("en-US,en;q=0.9,zh;q=0.8"), "en");
  assert.equal(preferredLanguage("en;q=0.4,zh;q=0.5"), "zh");
  assert.equal(preferredLanguage("ZH-cn"), "zh");
  assert.equal(preferredLanguage("en,zh"), "en");
  assert.equal(preferredLanguage("zh;q=0"), null);
  assert.equal(preferredLanguage("*"), null);
  assert.equal(preferredLanguage("fr-FR,fr;q=0.9"), null);
  assert.equal(preferredLanguage(""), null);
  assert.equal(preferredLanguage(null), null);
});

test("the language cookie is found by exact name", () => {
  assert.equal(readCookie("a=1; takion-lang=zh; b=2", "takion-lang"), "zh");
  assert.equal(readCookie("takion-lang=en-US", "takion-lang"), "en-US");
  assert.equal(readCookie("takion-lang=zh%2DCN", "takion-lang"), "zh-CN");
  assert.equal(readCookie("xtakion-lang=zh", "takion-lang"), null);
  assert.equal(readCookie("takion-lang", "takion-lang"), null);
  assert.equal(readCookie("", "takion-lang"), null);
  assert.equal(readCookie(null, "takion-lang"), null);
});

test("an internal navigation is recognised from the browser's own signal", () => {
  const base = { host: "tachino.top" };
  assert.equal(isInternalNavigation({ ...base, secFetchSite: "same-origin" }), true);
  assert.equal(isInternalNavigation({ ...base, secFetchSite: "same-site" }), true);
  assert.equal(isInternalNavigation({ ...base, secFetchSite: "cross-site" }), false);
  assert.equal(isInternalNavigation({ ...base, secFetchSite: "none" }), false);
  assert.equal(isInternalNavigation({ ...base, referer: "https://tachino.top/zh/" }), true);
  assert.equal(isInternalNavigation({ ...base, referer: "https://www.google.com/" }), false);
  assert.equal(isInternalNavigation({ ...base }), false);
  assert.equal(isInternalNavigation({ ...base, referer: "not a url" }), false);
});

/* ---------------------------------------------------------------------------
   THE WORKER — the rule as an actual response
   --------------------------------------------------------------------------- */

function edgeRequest(url, { country = "", headers = {} } = {}) {
  const request = new Request(url, { headers, redirect: "manual" });
  Object.defineProperty(request, "cf", { value: country ? { country } : undefined });
  return request;
}

function fakeAssets() {
  return {
    fetch: async (request) =>
      new Response(`asset:${new URL(request.url).pathname}`, {
        status: 200,
        headers: { "content-type": "text/html; charset=utf-8" },
      }),
  };
}

test("the Worker redirects a Chinese arrival to /zh/ and keeps the query", async () => {
  const response = await worker.fetch(
    edgeRequest("https://tachino.top/?from=note", { country: "CN" }),
    { ASSETS: fakeAssets() }
  );
  assert.equal(response.status, 302);
  assert.equal(response.headers.get("location"), "/zh/?from=note");
  assert.equal(response.headers.get("cache-control"), "no-store");
});

test("the Worker serves English from the assets binding for an English arrival", async () => {
  const response = await worker.fetch(
    edgeRequest("https://tachino.top/", { country: "US", headers: { "accept-language": "en-US" } }),
    { ASSETS: fakeAssets() }
  );
  assert.equal(response.status, 200);
  assert.equal(await response.text(), "asset:/");
});

test("the Worker passes deep pages through untouched", async () => {
  const response = await worker.fetch(
    edgeRequest("https://tachino.top/writing/", { country: "CN" }),
    { ASSETS: fakeAssets() }
  );
  assert.equal(response.status, 200);
  assert.equal(await response.text(), "asset:/writing/");
});

test("the Worker honours the switch cookie and internal clicks", async () => {
  const chosenEnglish = await worker.fetch(
    edgeRequest("https://tachino.top/", {
      country: "CN",
      headers: { cookie: "takion-lang=en", "accept-language": "zh-CN" },
    }),
    { ASSETS: fakeAssets() }
  );
  assert.equal(chosenEnglish.status, 200);

  const returningFromSwitch = await worker.fetch(
    edgeRequest("https://tachino.top/", {
      country: "CN",
      headers: { cookie: "takion-lang=zh", "accept-language": "zh-CN", "sec-fetch-site": "same-origin" },
    }),
    { ASSETS: fakeAssets() }
  );
  assert.equal(returningFromSwitch.status, 200);
});

test("the Worker accepts the country header when there is no cf object", async () => {
  const response = await worker.fetch(
    edgeRequest("https://tachino.top/", { headers: { "cf-ipcountry": "TW" } }),
    { ASSETS: fakeAssets() }
  );
  assert.equal(response.status, 302);
});

test("a missing assets binding is reported, not thrown", async () => {
  const response = await worker.fetch(edgeRequest("https://tachino.top/", { country: "US" }), {});
  assert.equal(response.status, 500);
  assert.match(await response.text(), /not bound/);
});
