"""PeerTube – freie, dezentrale Video-Plattform (AGPL-3.0, Fediverse).

Ablauf: OAuth-Client der Instanz holen → Login (Passwort-Grant) → Kanal bestimmen → Video hochladen.
Kleine Dateien gehen in einem Rutsch, große per fortsetzbarem Upload (Stück für Stück)."""
from __future__ import annotations

import json
import re
from pathlib import Path

import requests

from core import config, media as mediamod
from .base import Media, Platform, Result, check

PRIVACY = {"public": 1, "unlisted": 2, "private": 3, "internal": 4}
LICENCES = {"cc-by": 1, "cc-by-sa": 2, "cc-by-nd": 3, "cc-by-nc": 4, "cc-by-nc-sa": 5, "cc-by-nc-nd": 6, "cc0": 7}
RESUMABLE_FROM = 50 * 1024 * 1024
CHUNK = 8 * 1024 * 1024


def split_text(text: str, fallback: str) -> tuple[str, str, list[str]]:
    """Erste Zeile = Titel (3–120 Zeichen), Rest = Beschreibung, #Hashtags = Schlagwörter (max. 5)."""
    title, _, desc = text.strip().partition("\n")
    title = re.sub(r"\s+", " ", title).strip()
    if len(title) < 3:
        title = fallback
    tags = []
    for t in re.findall(r"(?<![\w/])#([\wäöüÄÖÜß-]{2,30})", text):
        if t.lower() not in [x.lower() for x in tags]:
            tags.append(t)
    return title[:120], desc.strip()[:10000], tags[:5]


class PeerTube(Platform):
    id, name = "peertube", "PeerTube"
    openness = "dezentral · Open Source (AGPL) · Video"
    text_limit, max_images, max_videos = 10000, 0, 1
    needs_media = True
    keys = ["PEERTUBE_INSTANCE", "PEERTUBE_USER", "PEERTUBE_PASSWORD"]
    note = ("Freie Video-Plattform im Fediverse. Erste Zeile = Videotitel, #Hashtags werden zu Schlagwörtern (max. 5). "
            "Ein ausgewähltes Bild wird zum Vorschaubild. Bilder vorher im Studio zu einem Video machen.")

    @property
    def base(self) -> str:
        return config.get("PEERTUBE_INSTANCE").rstrip("/") + "/api/v1"

    def login(self) -> dict:
        cl = check(requests.get(f"{self.base}/oauth-clients/local", timeout=20), "PeerTube-Client")
        r = requests.post(f"{self.base}/users/token", timeout=20, data={
            "client_id": cl["client_id"], "client_secret": cl["client_secret"], "grant_type": "password",
            "response_type": "code", "username": config.get("PEERTUBE_USER"), "password": config.get("PEERTUBE_PASSWORD")})
        if r.status_code == 401 and "otp" in r.text.lower():
            raise RuntimeError("PeerTube: Zwei-Faktor-Anmeldung ist aktiv – dann geht der Login per Schnittstelle nicht. Nutze ein eigenes Konto für Uploads.")
        return {"Authorization": f"Bearer {check(r, 'PeerTube-Anmeldung')['access_token']}"}

    def channel_id(self, h: dict) -> int:
        me = check(requests.get(f"{self.base}/users/me", headers=h, timeout=20), "PeerTube-Profil")
        chans = me.get("videoChannels") or []
        want = (config.get("PEERTUBE_CHANNEL") or "").strip().lstrip("@").split("@")[0]
        if want:
            for c in chans:
                if c.get("name") == want or c.get("displayName") == want:
                    return c["id"]
            raise RuntimeError(f"PeerTube: Kanal „{want}“ nicht gefunden. Vorhanden: {', '.join(c.get('name', '?') for c in chans)}")
        if not chans:
            raise RuntimeError("PeerTube: Dein Konto hat keinen Kanal.")
        return chans[0]["id"]

    def publish(self, text: str, media: list[Media], workdir: Path, options: dict) -> Result:
        vids = [m for m in media if m.kind == "video"]
        if not vids:
            raise RuntimeError("PeerTube braucht ein Video. Erzeuge im Studio aus deinen Bildern ein Kurzvideo.")
        f = mediamod.as_mp4(vids[0].path, workdir)
        h = self.login()
        title, desc, tags = split_text(text, options.get("title") or "Video")
        fields = {"channelId": str(self.channel_id(h)), "name": title, "description": desc,
                  "privacy": str(PRIVACY.get((config.get("PEERTUBE_PRIVACY") or "public").lower(), 1)),
                  "waitTranscoding": "true", "commentsPolicy": "1"}
        if options.get("lang") in ("de", "en", "fr", "es", "nl", "it"):
            fields["language"] = options["lang"]
        lic = LICENCES.get((config.get("PEERTUBE_LICENCE") or "").lower().replace(" ", "-"))
        if lic:
            fields["licence"] = str(lic)
        thumb = None
        img = next((m for m in options.get("all_media", []) if m.kind == "image"), None)
        if img:
            thumb = mediamod.as_jpeg(img.path, workdir, 1280, 4_000_000, (16 / 9 * 0.999, 16 / 9 * 1.001))
        size = f.stat().st_size
        if size < RESUMABLE_FROM:
            files = {"videofile": (f.name, open(f, "rb"), "video/mp4")}
            if thumb:
                files["thumbnailfile"] = (thumb.name, open(thumb, "rb"), "image/jpeg")
            data = list(fields.items()) + [("tags[]", t) for t in tags]
            try:
                d = check(requests.post(f"{self.base}/videos/upload", headers=h, data=data, files=files, timeout=1800), "PeerTube-Upload")
            finally:
                for v in files.values():
                    v[1].close()
        else:
            d = self._resumable(h, f, size, fields, tags, thumb)
        v = d.get("video") or d
        url = f"{config.get('PEERTUBE_INSTANCE').rstrip('/')}/w/{v.get('shortUUID') or v.get('uuid')}"
        return Result(True, url, "hochgeladen – PeerTube wandelt das Video jetzt um (dauert je nach Instanz einige Minuten)")

    def _resumable(self, h, f: Path, size: int, fields: dict, tags: list[str], thumb: Path | None) -> dict:
        meta = {k: (int(v) if k in ("channelId", "privacy", "licence", "commentsPolicy") else (v == "true" if v in ("true", "false") else v))
                for k, v in fields.items()}
        meta.update(filename=f.name, tags=tags)
        r = requests.post(f"{self.base}/videos/upload-resumable", headers={**h, "X-Upload-Content-Length": str(size),
                          "X-Upload-Content-Type": "video/mp4", "Content-Type": "application/json"}, data=json.dumps(meta), timeout=60)
        check(r, "PeerTube-Upload starten")
        loc = r.headers.get("Location")
        if not loc:
            raise RuntimeError("PeerTube: keine Upload-Adresse erhalten")
        from urllib.parse import urljoin
        loc = urljoin(config.get("PEERTUBE_INSTANCE").rstrip("/") + "/", loc)   # versteht //host/… und /pfad
        result = {}
        with open(f, "rb") as fh:
            start = 0
            while start < size:
                part = fh.read(CHUNK)
                end = start + len(part) - 1
                r = requests.put(loc, headers={**h, "Content-Type": "application/octet-stream", "Content-Length": str(len(part)),
                                 "Content-Range": f"bytes {start}-{end}/{size}"}, data=part, timeout=600)
                if r.status_code not in (200, 201, 308):
                    check(r, "PeerTube-Upload")
                if r.status_code in (200, 201):
                    result = r.json()
                start = end + 1
        if thumb and result.get("video", {}).get("id"):
            with open(thumb, "rb") as th:
                requests.put(f"{self.base}/videos/{result['video']['id']}", headers=h, timeout=60,
                             files={"thumbnailfile": (thumb.name, th, "image/jpeg")})
        return result
