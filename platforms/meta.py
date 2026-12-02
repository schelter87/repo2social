"""Threads und Instagram (offizielle Meta-APIs). Beide laden Medien von öffentlichen URLs."""
from __future__ import annotations

from pathlib import Path

import requests

from core import config, hosting, media as mediamod
from .base import Media, Platform, Result, check, poll


class Threads(Platform):
    id, name = "threads", "Threads"
    openness = "Meta · teilweise ans Fediverse angebunden"
    text_limit, max_images, max_videos, mix = 500, 20, 20, True
    needs_public_url = True
    keys = ["THREADS_USER_ID", "THREADS_TOKEN"]
    note = "Bis zu 20 Bilder/Videos gemischt als Karussell. Links sind klickbar."
    base = "https://graph.threads.net/v1.0"

    def _post(self, path, **params):
        params["access_token"] = config.get("THREADS_TOKEN")
        return check(requests.post(f"{self.base}/{path}", data=params, timeout=60), "Threads")

    def _get(self, path, **params):
        params["access_token"] = config.get("THREADS_TOKEN")
        return check(requests.get(f"{self.base}/{path}", params=params, timeout=30), "Threads")

    def _wait(self, cid):
        poll(lambda: self._get(cid, fields="status,error_message"),
             ok=lambda d: d.get("status") == "FINISHED", fail=lambda d: d.get("status") in ("ERROR", "EXPIRED"),
             what="Threads-Verarbeitung")

    def _container(self, m: Media, workdir: Path, carousel: bool, text: str | None) -> str:
        p = {}
        if m.kind == "image":
            p.update(media_type="IMAGE", image_url=hosting.public_url(mediamod.as_jpeg(m.path, workdir, 2048, 8_000_000)))
        else:
            p.update(media_type="VIDEO", video_url=hosting.public_url(mediamod.as_mp4(m.path, workdir, 300)))
        if m.alt:
            p["alt_text"] = m.alt[:1000]
        if carousel:
            p["is_carousel_item"] = "true"
        elif text:
            p["text"] = text
        cid = self._post(f"{config.get('THREADS_USER_ID')}/threads", **p)["id"]
        self._wait(cid)
        return cid

    def publish(self, text: str, media: list[Media], workdir: Path, options: dict) -> Result:
        uid = config.get("THREADS_USER_ID")
        if not media:
            cid = self._post(f"{uid}/threads", media_type="TEXT", text=text)["id"]
        elif len(media) == 1:
            cid = self._container(media[0], workdir, False, text)
        else:
            kids = [self._container(m, workdir, True, None) for m in media]
            cid = self._post(f"{uid}/threads", media_type="CAROUSEL", children=",".join(kids), text=text)["id"]
            self._wait(cid)
        pid = self._post(f"{uid}/threads_publish", creation_id=cid)["id"]
        try:
            url = self._get(pid, fields="permalink").get("permalink")
        except Exception:
            url = None
        return Result(True, url, "veröffentlicht")


class Instagram(Platform):
    id, name = "instagram", "Instagram"
    openness = "Meta · proprietär"
    text_limit, max_images, max_videos, mix = 2200, 10, 10, True
    needs_media = True
    needs_public_url = True
    keys = ["IG_USER_ID", "IG_ACCESS_TOKEN"]
    note = "Nur Business-/Creator-Konten. Links im Beitrag sind nicht klickbar, der Link-Sticker in Stories ist per API nicht möglich."

    @property
    def base(self):
        return f"https://{config.get('IG_API_HOST') or 'graph.instagram.com'}/v23.0"

    def _post(self, path, **params):
        params["access_token"] = config.get("IG_ACCESS_TOKEN")
        return check(requests.post(f"{self.base}/{path}", data=params, timeout=60), "Instagram")

    def _get(self, path, **params):
        params["access_token"] = config.get("IG_ACCESS_TOKEN")
        return check(requests.get(f"{self.base}/{path}", params=params, timeout=30), "Instagram")

    def _wait(self, cid):
        poll(lambda: self._get(cid, fields="status_code"), ok=lambda d: d.get("status_code") == "FINISHED",
             fail=lambda d: d.get("status_code") in ("ERROR", "EXPIRED"), what="Instagram-Verarbeitung", tries=100)

    def _url(self, m: Media, workdir: Path, story=False) -> tuple[str, str]:
        if m.kind == "image":
            aspect = None if story else (0.8, 1.91)        # Instagram-Feed: 4:5 bis 1,91:1
            return "image_url", hosting.public_url(mediamod.as_jpeg(m.path, workdir, 1440, 8_000_000, aspect))
        return "video_url", hosting.public_url(mediamod.as_mp4(m.path, workdir, 900 if not story else 60))

    def publish(self, text: str, media: list[Media], workdir: Path, options: dict) -> Result:
        uid = config.get("IG_USER_ID")
        if not media and not options.get("story_media"):
            raise RuntimeError("Instagram braucht mindestens ein Bild oder Video.")
        urls, extra = [], {}
        if media:
            if len(media) == 1:
                key, url = self._url(media[0], workdir)
                p = {key: url, "caption": text}
                if media[0].kind == "video":
                    p["media_type"] = "REELS"
                cid = self._post(f"{uid}/media", **p)["id"]
            else:
                kids = []
                for m in media:
                    key, url = self._url(m, workdir)
                    p = {key: url, "is_carousel_item": "true"}
                    if m.kind == "video":
                        p["media_type"] = "VIDEO"
                    k = self._post(f"{uid}/media", **p)["id"]
                    self._wait(k)
                    kids.append(k)
                cid = self._post(f"{uid}/media", media_type="CAROUSEL", children=",".join(kids), caption=text)["id"]
            self._wait(cid)
            pid = self._post(f"{uid}/media_publish", creation_id=cid)["id"]
            try:
                urls.append(self._get(pid, fields="permalink").get("permalink"))
            except Exception:
                pass
        # Stories: jedes Story-Medium wird eine eigene Story
        stories = 0
        for m in options.get("story_media") or []:
            key, url = self._url(m, workdir, story=True)
            cid = self._post(f"{uid}/media", **{key: url, "media_type": "STORIES"})["id"]
            self._wait(cid)
            self._post(f"{uid}/media_publish", creation_id=cid)
            stories += 1
        if stories:
            extra["stories"] = stories
        msg = "veröffentlicht" + (f" + {stories} Story" if stories else "")
        return Result(True, urls[0] if urls else None, msg, extra)
