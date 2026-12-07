# Chain owed — Nomes do Brasil (all steps need Imad's signed-in Chrome)

Local build is complete and verified. Nothing below can be done from the sandbox: the GitHub PAT cannot create repos (403) and Cloudflare sign-in is walled in the cloud browser. Batch with the other pending sites in ONE tab share.

1. **GitHub:** create repo `imadu020/nomes-brasil` (private), push local `main`.
2. **Cloudflare Pages:** create project `nomes-brasil` via the LEGACY flow ("Import an existing Git repository"). Settings: production branch `main`, framework None, build command EMPTY, output `/`. Confirm the live URL is https://nomes-brasil.pages.dev (build.py BASE assumes it — if the project name differs, update BASE in build.py, rebuild, re-push).
3. **Google Search Console:** add property, submit `sitemap.xml` (verification meta already in every head).
4. **Bing Webmaster:** add site + sitemap (msvalidate meta already in every head).
5. **GA4:** create property, put the measurement ID into the head snippet in `build.py`, rebuild, re-push.
6. **Adsterra:** register site, adult OFF, create Native + 300×250 + 728×90 + Smartlink units (**no popunder, no social bar**), paste invoke keys into `assets/js/ads.js` and the Smartlink URL into the footer in `build.py`, rebuild, re-push.
   - **Wave-4 slot structures (built 7 Dec 2026, all keys still EMPTY placeholders in `assets/js/ads.js` — nothing invented):** `page-top` (leaderboard, all pages), `page-bottom` (banner + native, all pages), `home-after-trending` (homepage, right after the trending list), `name-mid` (every name page, right after the meaning section), `list-mid` (list pages with >12 names, mid-list). All labelled (“Publicidade”), in-flow, never covering content. Owed: one invoke key per slot above once the site is registered.
   - **Printable / Smartlink (owed-with-keys):** the site now has a genuine printable — the printable shortlist and favourites list on `/favoritos/` (browser print / save-as-PDF; no file download exists and none was invented). When the Smartlink URL exists, wire it to the print actions on `/favoritos/` per the fleet pattern; until then the print buttons work with no Smartlink attached.
7. **IndexNow:** run `python3 tools/submit_indexnow.py` once the site is live (key `0887f741e83bb2fc6f39f6acdd5fd7fc`).
8. **WebMint hub:** add the Nomes do Brasil card to webmintpk.pages.dev; sibling sites add it to their fleet directories.
