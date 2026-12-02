"""Bluesky über das offene AT Protocol (MIT/Apache-2.0)."""
from __future__ import annotations

import mimetypes
import re
from datetime import datetime, timezone
from pathlib import Path

import requests

from core import config, media as mediamod
from .base import Media, Platform, Result, check

URL_RE = re.compile(r"https?://[^\s)\]]+")
TAG_RE = re.compile(r"(?:(?<=\s)|^)#([\wäöüÄÖÜß]+)", re.UNICODE)


def facets(text: str) -> list[dict]:
    """Links und Hashtags klickbar machen (Bluesky braucht Byte-Positionen)."""
    out = []
    b = text.encode("utf-8")

    def pos(i: int) -> int:
        return len(text[:i].encode("utf-8"))
    for m in URL_RE.finditer(text):
        url = m.group(0).rstrip(".,;:!?")
        out.append({"index": {"byteStart": pos(m.start()), "byteEnd": pos(m.start()) + len(url.encode())},
                    "features": [{"$type": "app.bsky.richtext.facet#link", "uri": url}]})
    for m in TAG_RE.finditer(text):
        tag = m.group(1)
        if tag.isdigit():
            continue
        s = pos(m.start())
        out.append({"index": {"byteStart": s, "byteEnd": s + len(("#" + tag).encode())},
                    "features": [{"$type": "app.bsky.richtext.facet#tag", "tag": tag}]})
    return [f for f in out if f["index"]["byteEnd"] <= len(b)]


class Bluesky(Platform):
    id, name = "bluesky", "Bluesky"
    openness = "offenes Protokoll (AT Protocol) · Open Source"
    text_limit, max_images, max_videos = 300, 4, 1
    keys = ["BLUESKY_HANDLE", "BLUESKY_APP_PASSWORD"]
    note = "Links und Hashtags werden klickbar. Ohne Medien gibt es eine Link-Vorschaukarte."

    def publish(self, text: str, media: list[Media], workdir: Path, options: dict) -> Result:
        pds = (config.get("BLUESKY_PDS") or "https://bsky.social").rstrip("/")
        s = check(requests.post(f"{pds}/xrpc/com.atproto.server.createSession", timeout=20,
                                json={"identifier": config.get("BLUESKY_HANDLE"), "password": config.get("BLUESKY_APP_PASSWORD")}),
                  "Bluesky-Anmeldung")
        h = {"Authorization": f"Bearer {s['accessJwt']}"}

        def upload(path: Path) -> dict:
            mime = mimetypes.guess_type(path.name)[0] or "application/octet-stream"
            r = requests.post(f"{pds}/xrpc/com.atproto.repo.uploadBlob", data=path.read_bytes(), timeout=600,
                              headers={**h, "Content-Type": mime})
            return check(r, "Bluesky-Upload")["blob"]

        embed = None
        imgs = [m for m in media if m.kind == "image"]
        vids = [m for m in media if m.kind == "video"]
        if vids:
            v = vids[0]
            f = mediamod.as_mp4(v.path, workdir, max_seconds=180)
            info = mediamod.probe_video(f)
            embed = {"$type": "app.bsky.embed.video", "video": upload(f), "alt": v.alt[:1000]}
            if info.get("w") and info.get("h"):
                embed["aspectRatio"] = {"width": info["w"], "height": info["h"]}
        elif imgs:
            items = []
            for m in imgs[:4]:
                f = mediamod.as_jpeg(m.path, workdir, 2000, 950_000)   # Bluesky: max. 1 MB pro Bild
                from PIL import Image
                w, hh = Image.open(f).size
                items.append({"alt": m.alt[:1000], "image": upload(f), "aspectRatio": {"width": w, "height": hh}})
            embed = {"$type": "app.bsky.embed.images", "images": items}
        elif options.get("link"):
            ext = {"uri": options["link"], "title": options.get("title", ""), "description": options.get("description", "")[:300]}
            if options.get("thumb"):
                ext["thumb"] = upload(mediamod.as_jpeg(Path(options["thumb"]), workdir, 1200, 950_000))
            embed = {"$type": "app.bsky.embed.external", "external": ext}

        record = {"$type": "app.bsky.feed.post", "text": text,
                  "createdAt": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
                  "facets": facets(text)}
        if options.get("lang"):
            record["langs"] = [options["lang"]]
        if embed:
            record["embed"] = embed
        d = check(requests.post(f"{pds}/xrpc/com.atproto.repo.createRecord", headers=h, timeout=30,
                                json={"repo": s["did"], "collection": "app.bsky.feed.post", "record": record}),
                  "Bluesky-Beitrag")
        rkey = d["uri"].rsplit("/", 1)[-1]
        return Result(True, f"https://bsky.app/profile/{s.get('handle', config.get('BLUESKY_HANDLE'))}/post/{rkey}", "veröffentlicht")
