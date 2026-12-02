"""Lemmy, Misskey (beide Fediverse, Open Source), LinkedIn und TikTok (OAuth) sowie
Plattformen ohne Schnittstelle, für die das Tool ein Paket zum Hochladen von Hand vorbereitet."""
from __future__ import annotations

import mimetypes
import re
import time
from datetime import date
from pathlib import Path

import requests

from core import config, media as mediamod
from .base import Media, Platform, Result, check, poll


# ====================================================================== Lemmy
class Lemmy(Platform):
    id, name = "lemmy", "Lemmy"
    openness = "dezentral · Open Source (AGPL) · Foren/Link-Communities"
    text_limit, max_images, max_videos = 10000, 4, 0
    keys = ["LEMMY_INSTANCE", "LEMMY_USER", "LEMMY_PASSWORD", "LEMMY_COMMUNITIES"]
    note = "Erste Zeile des Textes = Titel. Postet als Link-Beitrag in jede eingetragene Community (Crossposting). Bilder werden in den Text eingebettet."

    def publish(self, text: str, media: list[Media], workdir: Path, options: dict) -> Result:
        base = config.get("LEMMY_INSTANCE").rstrip("/")
        v4 = requests.get(f"{base}/api/v3/site", timeout=15).status_code == 404
        api = f"{base}/api/v4" if v4 else f"{base}/api/v3"
        login = check(requests.post(f"{api}/account/auth/login" if v4 else f"{api}/user/login", timeout=20, json={
            "username_or_email": config.get("LEMMY_USER"), "password": config.get("LEMMY_PASSWORD")}), "Lemmy-Anmeldung")
        jwt = login.get("jwt")
        if not jwt:
            raise RuntimeError("Lemmy: Anmeldung fehlgeschlagen (2-Faktor aktiv? Dann ist ein Login per API nicht möglich).")
        h = {"Authorization": f"Bearer {jwt}"}
        title, _, body = text.partition("\n")
        title = title.strip()[:200] or options.get("title", "Beitrag")
        body = body.strip()
        # Bilder hochladen und als Markdown einbetten
        urls = []
        for m in media[:4]:
            if m.kind != "image":
                continue
            f = mediamod.as_jpeg(m.path, workdir, 2048, 4_000_000)
            try:
                with open(f, "rb") as fh:
                    if v4:
                        r = requests.post(f"{api}/image", headers=h, files={"images[]": (f.name, fh, "image/jpeg")}, timeout=120)
                        d = check(r, "Lemmy-Bild")
                        u = d.get("image_url") or (f"{base}/api/v4/image/{d['files'][0]['file']}" if d.get("files") else None)
                    else:
                        r = requests.post(f"{base}/pictrs/image", headers=h, cookies={"jwt": jwt},
                                          files={"images[]": (f.name, fh, "image/jpeg")}, timeout=120)
                        d = check(r, "Lemmy-Bild")
                        u = f"{base}/pictrs/image/{d['files'][0]['file']}"
                if u:
                    urls.append((u, m.alt))
            except Exception:
                pass
        if urls:
            body += "\n\n" + "\n\n".join(f"![{alt or 'Bild'}]({u})" for u, alt in urls)
        link = options.get("full_link") or options.get("link")
        posted, errors = [], []
        for comm in [c.strip().lstrip("!") for c in config.get("LEMMY_COMMUNITIES").split(",") if c.strip()]:
            try:
                cv = check(requests.get(f"{api}/community", params={"name": comm}, headers=h, timeout=20), f"Community {comm}")
                cid = cv["community_view"]["community"]["id"]
                post = {"name": title, "community_id": cid, "body": body or None}
                if link:
                    post["url"] = link
                elif urls:
                    post["url"] = urls[0][0]
                d = check(requests.post(f"{api}/post", headers=h, json=post, timeout=30), f"Beitrag in {comm}")
                pv = d["post_view"]["post"]
                posted.append(pv.get("ap_id") or f"{base}/post/{pv['id']}")
                time.sleep(2)   # Lemmy-Instanzen begrenzen schnelle Folgebeiträge
            except Exception as e:
                errors.append(f"{comm}: {e}")
        if not posted:
            raise RuntimeError("; ".join(errors) or "keine Community eingetragen")
        msg = f"in {len(posted)} Community/ies veröffentlicht" + (f" · Fehler: {'; '.join(errors)}" if errors else "")
        return Result(True, posted[0], msg, {"urls": posted})


# ====================================================================== Misskey / Sharkey
class Misskey(Platform):
    id, name = "misskey", "Misskey / Sharkey"
    openness = "dezentral · Open Source (AGPL)"
    text_limit, max_images, max_videos, mix = 3000, 4, 4, True
    keys = ["MISSKEY_INSTANCE", "MISSKEY_TOKEN"]
    note = "Fediverse-Plattform aus Japan, beliebt bei Kunst- und Tech-Leuten. Token: Einstellungen → API → Zugangstoken (Rechte: Notizen schreiben, Drive schreiben)."

    def publish(self, text: str, media: list[Media], workdir: Path, options: dict) -> Result:
        base, tok = config.get("MISSKEY_INSTANCE").rstrip("/"), config.get("MISSKEY_TOKEN")
        ids = []
        for m in media:
            f = mediamod.as_jpeg(m.path, workdir, 2560, 8_000_000) if m.kind == "image" else mediamod.as_mp4(m.path, workdir)
            with open(f, "rb") as fh:
                d = check(requests.post(f"{base}/api/drive/files/create", data={"i": tok, "comment": m.alt[:512]} if m.alt else {"i": tok},
                                        files={"file": (f.name, fh, mimetypes.guess_type(f.name)[0])}, timeout=600), "Misskey-Upload")
            ids.append(d["id"])
        body = {"i": tok, "text": text, "visibility": "public"}
        if ids:
            body["fileIds"] = ids
        d = check(requests.post(f"{base}/api/notes/create", json=body, timeout=60), "Misskey-Notiz")
        return Result(True, f"{base}/notes/{d['createdNote']['id']}", "veröffentlicht")


# ====================================================================== LinkedIn (OAuth)
LTF_RESERVED = re.compile(r"([\\|{}@\[\]()<>*_~])")


def linkedin_text(text: str) -> str:
    """LinkedIn 'Little Text Format': Sonderzeichen maskieren, #Hashtags als echte Hashtags."""
    out = LTF_RESERVED.sub(r"\\\1", text)
    return re.sub(r"(?<![\w\\])#(\w+)", lambda m: "{hashtag|\\#|" + m.group(1) + "}", out)


def linkedin_version() -> str:
    """LinkedIn will eine Versionsangabe JJJJMM; ältere als ~1 Jahr werden abgeschaltet."""
    v = config.get("LINKEDIN_VERSION")
    if v:
        return v
    d = date.today()
    m = d.month - 2
    y = d.year + (m - 1) // 12 if m < 1 else d.year
    m = (m - 1) % 12 + 1
    return f"{y}{m:02d}"


class LinkedIn(Platform):
    id, name = "linkedin", "LinkedIn"
    openness = "Microsoft · proprietär · API für eigenes Profil kostenlos"
    text_limit, max_images, max_videos = 3000, 9, 0
    keys = ["LINKEDIN_CLIENT_ID", "LINKEDIN_CLIENT_SECRET", "LINKEDIN_ACCESS_TOKEN"]
    note = "Postet auf dein persönliches Profil (Produkt „Share on LinkedIn“). Videos bitte von Hand hochladen (Export-Paket)."
    oauth = True

    def _h(self):
        return {"Authorization": f"Bearer {config.get('LINKEDIN_ACCESS_TOKEN')}", "LinkedIn-Version": linkedin_version(),
                "X-Restli-Protocol-Version": "2.0.0"}

    def publish(self, text: str, media: list[Media], workdir: Path, options: dict) -> Result:
        author = config.get("LINKEDIN_PERSON_URN")
        if not author:
            d = check(requests.get("https://api.linkedin.com/v2/userinfo", headers={"Authorization": f"Bearer {config.get('LINKEDIN_ACCESS_TOKEN')}"}, timeout=20), "LinkedIn-Profil")
            author = f"urn:li:person:{d['sub']}"
            config.save({"LINKEDIN_PERSON_URN": author})
        imgs = []
        for m in [x for x in media if x.kind == "image"][:9]:
            f = mediamod.as_jpeg(m.path, workdir, 2048, 8_000_000)
            d = check(requests.post("https://api.linkedin.com/rest/images?action=initializeUpload", headers=self._h(), timeout=30,
                                    json={"initializeUploadRequest": {"owner": author}}), "LinkedIn-Bild vorbereiten")
            up, urn = d["value"]["uploadUrl"], d["value"]["image"]
            check(requests.put(up, data=f.read_bytes(), headers={"Authorization": self._h()["Authorization"]}, timeout=300), "LinkedIn-Bild hochladen")
            imgs.append({"id": urn, "altText": (m.alt or "")[:4086]})
        post = {"author": author, "commentary": linkedin_text(text), "visibility": "PUBLIC",
                "distribution": {"feedDistribution": "MAIN_FEED", "targetEntities": [], "thirdPartyDistributionChannels": []},
                "lifecycleState": "PUBLISHED", "isReshareDisabledByAuthor": False}
        if len(imgs) == 1:
            post["content"] = {"media": imgs[0]}
        elif len(imgs) > 1:
            post["content"] = {"multiImage": {"images": imgs}}
        r = requests.post("https://api.linkedin.com/rest/posts", headers=self._h(), json=post, timeout=60)
        check(r, "LinkedIn-Beitrag")
        urn = r.headers.get("x-restli-id")
        return Result(True, f"https://www.linkedin.com/feed/update/{urn}/" if urn else None, "veröffentlicht")


# ====================================================================== TikTok (OAuth, Entwurf in die App)
class TikTok(Platform):
    id, name = "tiktok", "TikTok"
    openness = "ByteDance · proprietär"
    text_limit, max_images, max_videos = 2200, 0, 1
    needs_media = True
    keys = ["TIKTOK_CLIENT_KEY", "TIKTOK_CLIENT_SECRET", "TIKTOK_ACCESS_TOKEN"]
    note = ("Schickt das Video als Entwurf in deine TikTok-App (Benachrichtigung im Posteingang). Dort Musik, Text und "
            "Sichtbarkeit wählen und veröffentlichen. Bilder vorher im Studio zu einem Video machen.")
    oauth = True

    def _token(self) -> str:
        exp = float(config.get("TIKTOK_EXPIRES") or 0)
        if exp and time.time() > exp - 120 and config.get("TIKTOK_REFRESH_TOKEN"):
            d = check(requests.post("https://open.tiktokapis.com/v2/oauth/token/", timeout=20, data={
                "client_key": config.get("TIKTOK_CLIENT_KEY"), "client_secret": config.get("TIKTOK_CLIENT_SECRET"),
                "grant_type": "refresh_token", "refresh_token": config.get("TIKTOK_REFRESH_TOKEN")}), "TikTok-Token erneuern")
            config.save({"TIKTOK_ACCESS_TOKEN": d["access_token"], "TIKTOK_REFRESH_TOKEN": d.get("refresh_token", ""),
                         "TIKTOK_EXPIRES": str(time.time() + int(d.get("expires_in", 86400)))})
        return config.get("TIKTOK_ACCESS_TOKEN")

    def publish(self, text: str, media: list[Media], workdir: Path, options: dict) -> Result:
        vids = [m for m in media if m.kind == "video"]
        if not vids:
            raise RuntimeError("TikTok braucht ein Video. Erzeuge im Studio aus deinen Bildern ein Kurzvideo (9:16).")
        f = mediamod.as_mp4(vids[0].path, workdir)
        size = f.stat().st_size
        h = {"Authorization": f"Bearer {self._token()}", "Content-Type": "application/json; charset=UTF-8"}
        chunk = size if size <= 64 * 1024 * 1024 else 10 * 1024 * 1024
        n = 1 if chunk == size else -(-size // chunk)
        if n > 1:
            chunk = -(-size // n)
        d = check(requests.post("https://open.tiktokapis.com/v2/post/publish/inbox/video/init/", headers=h, timeout=30,
                                json={"source_info": {"source": "FILE_UPLOAD", "video_size": size, "chunk_size": chunk, "total_chunk_count": n}}),
                  "TikTok-Upload starten")
        if (d.get("error") or {}).get("code") not in (None, "ok"):
            raise RuntimeError(f"TikTok: {d['error'].get('message')}")
        up, pid = d["data"]["upload_url"], d["data"]["publish_id"]
        with open(f, "rb") as fh:
            for i in range(n):
                part = fh.read(chunk)
                start = i * chunk
                check(requests.put(up, data=part, timeout=600, headers={
                    "Content-Type": "video/mp4", "Content-Length": str(len(part)),
                    "Content-Range": f"bytes {start}-{start + len(part) - 1}/{size}"}), "TikTok-Upload")
        st = poll(lambda: check(requests.post("https://open.tiktokapis.com/v2/post/publish/status/fetch/", headers=h, timeout=20,
                                              json={"publish_id": pid}), "TikTok-Status").get("data", {}),
                  ok=lambda x: x.get("status") in ("SEND_TO_USER_INBOX", "PUBLISH_COMPLETE"),
                  fail=lambda x: x.get("status") == "FAILED", what="TikTok-Verarbeitung", tries=60, delay=4)
        return Result(True, None, "Entwurf ist in deiner TikTok-App – Benachrichtigung öffnen, Text einfügen und veröffentlichen.",
                      {"manual_text": True})


# ====================================================================== Plattformen ohne Schnittstelle
class Manual(Platform):
    """Keine (freie) Schnittstelle: Das Tool baut ein passendes Paket + Text zum Kopieren und öffnet die Upload-Seite."""
    manual = True
    keys: list[str] = []

    def __init__(self, id, name, upload_url, text_limit, howto, max_images=10, max_videos=1, mix=False, video_max=None, prefer="9:16"):
        self.id, self.name, self.upload_url = id, name, upload_url
        self.text_limit, self.max_images, self.max_videos, self.mix = text_limit, max_images, max_videos, mix
        self.howto, self.video_max, self.prefer = howto, video_max, prefer
        self.openness = "von Hand · Paket zum Hochladen"
        self.note = howto

    def configured(self) -> bool:
        return True

    def describe(self) -> dict:
        d = super().describe()
        d.update(manual=True, upload_url=self.upload_url, video_max=self.video_max, prefer=self.prefer)
        return d

    def publish(self, text, media, workdir, options) -> Result:
        return Result(True, self.upload_url, "Paket bereit – herunterladen, Text kopieren, Upload-Seite öffnen.", {"manual": True})


MANUAL = [
    Manual("twitch", "Twitch-Story", "https://www.twitch.tv/", 300,
           "Twitch-Storys gibt es nur in der Twitch-App (Handy): Story erstellen → Video/Bild aus der Galerie wählen. Videos bis 60 Sekunden, Hochformat 9:16.",
           max_images=1, max_videos=1, video_max=60),
    Manual("tiktok_manual", "TikTok (von Hand)", "https://www.tiktok.com/upload", 2200,
           "Ohne eigene TikTok-App-Registrierung: Video herunterladen, auf tiktok.com/upload oder in der App hochladen, Text einfügen.",
           max_images=35, max_videos=1),
    Manual("youtube", "YouTube Shorts", "https://studio.youtube.com/", 5000,
           "Hochformat-Video in YouTube Studio oder in der YouTube-App hochladen. Erste Zeile als Titel verwenden.",
           max_images=0, max_videos=1),
    Manual("xing", "Xing", "https://www.xing.com/", 3000,
           "Xing bietet keine Schnittstelle zum Posten mehr an. Auf xing.com „Beitrag teilen“ wählen, Text einfügen, Bild anhängen.",
           max_images=1, max_videos=1),
    Manual("linkedin_manual", "LinkedIn (von Hand)", "https://www.linkedin.com/feed/?shareActive=true", 3000,
           "Ohne LinkedIn-App-Registrierung: Beitrag starten, Text einfügen, Bilder oder Video anhängen.", max_images=20, max_videos=1),
    Manual("facebook", "Facebook", "https://www.facebook.com/", 5000,
           "Beitrag oder Story auf Facebook erstellen, Text einfügen, Medien anhängen.", max_images=10, max_videos=1, mix=True),
    Manual("reddit", "Reddit", "https://www.reddit.com/submit", 10000,
           "Passendes Subreddit wählen und dessen Regeln lesen. Erste Zeile = Titel.", max_images=20, max_videos=1),
    Manual("whatsapp", "WhatsApp-Status / -Kanal", "https://web.whatsapp.com/", 1000,
           "Status oder Kanal-Beitrag in der WhatsApp-App erstellen. Videos am besten im Hochformat.", max_images=1, max_videos=1),
    Manual("pinterest", "Pinterest", "https://www.pinterest.com/pin-creation-tool/", 500,
           "Pin erstellen, Bild hochladen, Link als Ziel-URL eintragen.", max_images=1, max_videos=1, prefer="4:5"),
]
