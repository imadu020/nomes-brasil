#!/usr/bin/env python3
"""Submit all Nomes do Brasil sitemap URLs to IndexNow. Run ONLY after
the site is live and the key file is reachable at the site root."""
import re, urllib.request, json
BASE = "https://nomes-brasil.pages.dev"
KEY = "0887f741e83bb2fc6f39f6acdd5fd7fc"
sm = urllib.request.urlopen(BASE + "/sitemap.xml", timeout=30).read().decode()
urls = re.findall(r"<loc>(.*?)</loc>", sm)
payload = {"host": "nomes-brasil.pages.dev", "key": KEY,
           "keyLocation": f"{BASE}/{KEY}.txt", "urlList": urls}
req = urllib.request.Request("https://api.indexnow.org/indexnow",
                             data=json.dumps(payload).encode(),
                             headers={"Content-Type": "application/json"})
with urllib.request.urlopen(req, timeout=30) as r:
    print("IndexNow:", r.status, f"({len(urls)} URLs)")
