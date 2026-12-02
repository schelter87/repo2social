"""Link kürzen. Reihenfolge: Shlink (MIT) → YOURLS (MIT) → Bitly → is.gd → TinyURL → Originallink."""
from __future__ import annotations

import requests

from . import config


def shorten(url: str) -> dict:
    tried = []
    if config.get("SHLINK_URL") and config.get("SHLINK_API_KEY"):
        try:
            r = requests.post(config.get("SHLINK_URL").rstrip("/") + "/rest/v3/short-urls",
                              headers={"X-Api-Key": config.get("SHLINK_API_KEY")},
                              json={"longUrl": url, "findIfExists": True}, timeout=15)
            r.raise_for_status()
            return {"short": r.json()["shortUrl"], "service": "Shlink"}
        except Exception as e:
            tried.append(f"Shlink: {e}")
    if config.get("YOURLS_URL") and config.get("YOURLS_SIGNATURE"):
        try:
            r = requests.get(config.get("YOURLS_URL"), timeout=15, params={
                "signature": config.get("YOURLS_SIGNATURE"), "action": "shorturl", "format": "json", "url": url})
            d = r.json()
            if d.get("shorturl"):
                return {"short": d["shorturl"], "service": "YOURLS"}
            tried.append(f"YOURLS: {d.get('message')}")
        except Exception as e:
            tried.append(f"YOURLS: {e}")
    if config.get("BITLY_TOKEN"):
        try:
            r = requests.post("https://api-ssl.bitly.com/v4/shorten", json={"long_url": url}, timeout=15,
                              headers={"Authorization": f"Bearer {config.get('BITLY_TOKEN')}"})
            r.raise_for_status()
            return {"short": r.json()["link"], "service": "Bitly"}
        except Exception as e:
            tried.append(f"Bitly: {e}")
    for name, api in (("is.gd", "https://is.gd/create.php?format=simple&url="),
                      ("TinyURL", "https://tinyurl.com/api-create.php?url=")):
        try:
            r = requests.get(api + requests.utils.quote(url, safe=""), timeout=15)
            if r.ok and r.text.startswith("http"):
                return {"short": r.text.strip(), "service": name}
            tried.append(f"{name}: {r.status_code}")
        except Exception as e:
            tried.append(f"{name}: {e.__class__.__name__}")
    return {"short": url, "service": "ungekürzt", "errors": tried}
