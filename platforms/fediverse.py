"""Mastodon-API: Mastodon, Pixelfed, GoToSocial, Akkoma, Pleroma, Hometown … (alles Open Source)."""
from __future__ import annotations

import mimetypes
import uuid
from pathlib import Path

import requests

from core import config, media as mediamod
from .base import Media, Platform, Result, check, poll


class Mastodon(Platform):
    id, name = "mastodon", "Mastodon"
    openness = "dezentral · Open Source (AGPL)"
    text_limit, max_images, max_videos = 500, 4, 1
    keys = ["MASTODON_INSTANCE", "MASTODON_TOKEN"]
    note = "Links sind klickbar und bekommen eine Vorschaukarte. Funktioniert mit jeder Instanz, die die Mastodon-API spricht (GoToSocial, Akkoma …)."
    prefix = "MASTODON"
    media_api = "/api/v2/media"

    def _base(self):
        return config.get(f"{self.prefix}_INSTANCE").rstrip("/"), {"Authorization": f"Bearer {config.get(f'{self.prefix}_TOKEN')}"}

    def limit_from_instance(self) -> int:
        try:
            base, h = self._base()
            d = requests.get(f"{base}/api/v2/instance", timeout=10).json()
            return int(d["configuration"]["statuses"]["max_characters"])
        except Exception:
            return self.text_limit

    def publish(self, text: str, media: list[Media], workdir: Path, options: dict) -> Result:
        base, h = self._base()
        ids = []
        for m in media:
            f = mediamod.as_jpeg(m.path, workdir, 2560, 8_000_000) if m.kind == "image" else mediamod.as_mp4(m.path, workdir)
            mime = mimetypes.guess_type(f.name)[0] or "application/octet-stream"
            with open(f, "rb") as fh:
                r = requests.post(base + self.media_api, headers=h, timeout=600,
                                  files={"file": (f.name, fh, mime)}, data={"description": m.alt[:1500]})
            d = check(r, f"{self.name}-Upload")
            if r.status_code == 202 or not d.get("url"):
                poll(lambda: requests.get(f"{base}/api/v1/media/{d['id']}", headers=h, timeout=20),
                     ok=lambda resp: resp.status_code == 200 and resp.json().get("url"), what="Medienverarbeitung")
            ids.append(d["id"])
        data = [("status", text)] + [("media_ids[]", i) for i in ids]
        if options.get("visibility"):
            data.append(("visibility", options["visibility"]))
        r = requests.post(f"{base}/api/v1/statuses", headers={**h, "Idempotency-Key": uuid.uuid4().hex}, data=data, timeout=60)
        d = check(r, f"{self.name}-Beitrag")
        return Result(True, d.get("url"), "veröffentlicht")


class Pixelfed(Mastodon):
    id, name = "pixelfed", "Pixelfed"
    openness = "dezentral · Open Source (AGPL) · Instagram-Alternative"
    text_limit, max_images, max_videos = 500, 10, 1
    needs_media = True
    keys = ["PIXELFED_INSTANCE", "PIXELFED_TOKEN"]
    note = "Bildplattform im Fediverse. Beiträge brauchen mindestens ein Bild."
    prefix = "PIXELFED"
    media_api = "/api/v1/media"
