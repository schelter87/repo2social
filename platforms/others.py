"""X (unter Vorbehalt), Telegram, Discord."""
from __future__ import annotations

import json
import mimetypes
from pathlib import Path

import requests

from core import config, media as mediamod
from .base import Media, Platform, Result, check, poll


class X(Platform):
    id, name = "x", "X (Twitter)"
    openness = "proprietär · API kostenpflichtig"
    text_limit, max_images, max_videos = 280, 4, 1
    keys = ["X_API_KEY", "X_API_SECRET", "X_ACCESS_TOKEN", "X_ACCESS_SECRET"]
    note = "Unter Vorbehalt: Abrechnung pro Beitrag, Beiträge mit Link kosten deutlich mehr. Video-Upload experimentell."
    api = "https://api.x.com/2"

    def _auth(self):
        from requests_oauthlib import OAuth1
        return OAuth1(config.get("X_API_KEY"), config.get("X_API_SECRET"),
                      config.get("X_ACCESS_TOKEN"), config.get("X_ACCESS_SECRET"))

    def _upload_image(self, f: Path) -> str:
        with open(f, "rb") as fh:
            r = requests.post(f"{self.api}/media/upload", auth=self._auth(), timeout=120,
                              files={"media": (f.name, fh, "image/jpeg")}, data={"media_category": "tweet_image"})
        d = check(r, "X-Bildupload")
        return (d.get("data") or d)["id"]

    def _upload_video(self, f: Path) -> str:
        size = f.stat().st_size
        d = check(requests.post(f"{self.api}/media/upload/initialize", auth=self._auth(), timeout=60,
                                json={"media_type": "video/mp4", "total_bytes": size, "media_category": "tweet_video"}),
                  "X-Video-Init")
        mid = (d.get("data") or d)["id"]
        with open(f, "rb") as fh:
            i = 0
            while chunk := fh.read(4 * 1024 * 1024):
                check(requests.post(f"{self.api}/media/upload/{mid}/append", auth=self._auth(), timeout=300,
                                    files={"media": ("chunk", chunk, "application/octet-stream")},
                                    data={"segment_index": i}), "X-Video-Append")
                i += 1
        d = check(requests.post(f"{self.api}/media/upload/{mid}/finalize", auth=self._auth(), timeout=60), "X-Video-Finalize")
        info = (d.get("data") or d).get("processing_info")
        if info:
            poll(lambda: (check(requests.get(f"{self.api}/media/upload", auth=self._auth(), timeout=30,
                                             params={"command": "STATUS", "media_id": mid}), "X-Status").get("data") or {})
                 .get("processing_info", {}),
                 ok=lambda p: p.get("state") in (None, "succeeded"), fail=lambda p: p.get("state") == "failed",
                 what="X-Videoverarbeitung", tries=100, delay=5)
        return mid

    def publish(self, text: str, media: list[Media], workdir: Path, options: dict) -> Result:
        ids = []
        for m in media:
            if m.kind == "image":
                ids.append(self._upload_image(mediamod.as_jpeg(m.path, workdir, 2048, 4_900_000)))
            else:
                ids.append(self._upload_video(mediamod.as_mp4(m.path, workdir, 140)))
        body = {"text": text}
        if ids:
            body["media"] = {"media_ids": ids}
        d = check(requests.post(f"{self.api}/tweets", auth=self._auth(), json=body, timeout=60), "X-Beitrag")
        tid = d["data"]["id"]
        return Result(True, f"https://x.com/i/web/status/{tid}", "veröffentlicht")


class Telegram(Platform):
    id, name = "telegram", "Telegram-Kanal"
    openness = "Clients Open Source (GPL) · Bot-API frei"
    text_limit, max_images, max_videos, mix = 1024, 10, 10, True
    keys = ["TELEGRAM_BOT_TOKEN", "TELEGRAM_CHAT_ID"]
    note = "Postet in deinen Kanal oder deine Gruppe. Bis zu 10 Bilder/Videos als Album."

    def publish(self, text: str, media: list[Media], workdir: Path, options: dict) -> Result:
        api = f"https://api.telegram.org/bot{config.get('TELEGRAM_BOT_TOKEN')}"
        chat = config.get("TELEGRAM_CHAT_ID")
        files, group = {}, []
        for i, m in enumerate(media):
            f = mediamod.as_jpeg(m.path, workdir, 2560, 9_500_000) if m.kind == "image" else mediamod.as_mp4(m.path, workdir)
            files[f"f{i}"] = (f.name, open(f, "rb"), mimetypes.guess_type(f.name)[0])
            item = {"type": "photo" if m.kind == "image" else "video", "media": f"attach://f{i}"}
            if i == 0:
                item["caption"] = text
            group.append(item)
        try:
            if not media:
                d = check(requests.post(f"{api}/sendMessage", data={"chat_id": chat, "text": text}, timeout=60), "Telegram")
                msg = d["result"]
            elif len(media) == 1:
                method, field = ("sendPhoto", "photo") if media[0].kind == "image" else ("sendVideo", "video")
                d = check(requests.post(f"{api}/{method}", data={"chat_id": chat, "caption": text},
                                        files={field: files["f0"]}, timeout=600), "Telegram")
                msg = d["result"]
            else:
                d = check(requests.post(f"{api}/sendMediaGroup", data={"chat_id": chat, "media": json.dumps(group)},
                                        files=files, timeout=900), "Telegram")
                msg = d["result"][0]
        finally:
            for v in files.values():
                v[1].close()
        url = None
        if str(chat).startswith("@"):
            url = f"https://t.me/{chat[1:]}/{msg['message_id']}"
        return Result(True, url, "veröffentlicht")


class Discord(Platform):
    id, name = "discord", "Discord"
    openness = "proprietär · Webhooks frei"
    text_limit, max_images, max_videos, mix = 2000, 10, 10, True
    keys = ["DISCORD_WEBHOOK_URL"]
    note = "Postet über einen Webhook in einen Kanal deines Servers. Dateien max. ~10 MB."

    def publish(self, text: str, media: list[Media], workdir: Path, options: dict) -> Result:
        files = {}
        skipped = 0
        for i, m in enumerate(media):
            f = mediamod.as_jpeg(m.path, workdir, 2048, 8_000_000) if m.kind == "image" else mediamod.as_mp4(m.path, workdir)
            if f.stat().st_size > 10_000_000:
                skipped += 1
                continue
            files[f"files[{i}]"] = (f.name, open(f, "rb"), mimetypes.guess_type(f.name)[0])
        try:
            r = requests.post(config.get("DISCORD_WEBHOOK_URL") + "?wait=true", timeout=600,
                              data={"payload_json": json.dumps({"content": text})}, files=files or None)
            d = check(r, "Discord")
        finally:
            for v in files.values():
                v[1].close()
        msg = "veröffentlicht" + (f" ({skipped} Datei(en) zu groß, weggelassen)" if skipped else "")
        return Result(True, None, msg, {"message_id": d.get("id")})
