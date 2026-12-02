#!/usr/bin/env python3
"""repo2social – GitHub-Projekte als Beiträge auf Mastodon, Bluesky, Threads, Instagram & Co.

Start:  python app.py      → öffnet http://localhost:8787
Lizenz: MIT-0 (siehe LICENSE) – frei nutzbar, auch ohne Namensnennung
"""
from __future__ import annotations

import json
import os
import re
import shutil
import threading
import time
import traceback
import uuid
import webbrowser
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from fastapi import Body, FastAPI, File, HTTPException, UploadFile
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles

from core import (captions, cards, config, export as exportmod, github, hosting, lang as langmod, media as mediamod,
                  shortlink, shots, sites, studio)
from platforms import REGISTRY
from platforms.base import Media

ROOT = Path(__file__).resolve().parent
DATA = config.DATA_DIR
PORT = int(os.environ.get("PORT", "8787"))
VERSION = "0.5.0"
ORIGINAL_REPO = os.environ.get("R2S_ORIGINAL_REPO", "schelter87/repo2social")   # Forks: hier das eigene Repo eintragen

app = FastAPI(title="repo2social")
app.mount("/static", StaticFiles(directory=ROOT / "static"), name="static")

@app.middleware("http")
async def local_only(request, call_next):
    """Über einen Tunnel ist NUR /pub/… erreichbar – Oberfläche, API und Zugangsdaten bleiben lokal."""
    host = (request.headers.get("host") or "").split(":")[0]
    forwarded = any(h in request.headers for h in ("cf-connecting-ip", "x-forwarded-for", "x-real-ip", "forwarded"))
    if (forwarded or host not in ("localhost", "127.0.0.1", "[::1]")) and not request.url.path.startswith("/pub/"):
        return JSONResponse({"error": "nur lokal erreichbar"}, status_code=403)
    return await call_next(request)


PROJECTS: dict[str, dict] = {}
_lock = threading.Lock()
SAFE = re.compile(r"^[\w.-]+$")


# ------------------------------------------------------------------ Hilfen
def pdir(pid: str) -> Path:
    if not SAFE.match(pid):
        raise HTTPException(400, "ungültige Projekt-ID")
    return DATA / pid


def save_state(pid: str) -> None:
    st = PROJECTS[pid]
    (pdir(pid) / "project.json").write_text(json.dumps(st, indent=1, default=str), encoding="utf-8")


def load_state(pid: str) -> dict:
    if pid not in PROJECTS:
        f = pdir(pid) / "project.json"
        if not f.exists():
            raise HTTPException(404, "Projekt nicht gefunden")
        PROJECTS[pid] = json.loads(f.read_text(encoding="utf-8"))
    return PROJECTS[pid]


def add_items(st: dict, items: list[dict]) -> list[dict]:
    for it in items:
        it.setdefault("id", uuid.uuid4().hex[:8])
        it.setdefault("alt", "")
        st["items"].append(it)
    return items


def job(pid: str, kind: str, fn) -> None:
    st = PROJECTS[pid]
    st["job"] = {"kind": kind, "status": "running", "log": [], "started": time.time()}

    def log(msg: str):
        st["job"]["log"].append(msg)

    def run():
        try:
            fn(log)
            st["job"]["status"] = "done"
        except Exception as e:
            traceback.print_exc()
            st["job"]["status"] = "error"
            st["job"]["error"] = str(e)
        finally:
            save_state(pid)
    threading.Thread(target=run, daemon=True).start()


def err(e: Exception, code: int = 400):
    return JSONResponse({"error": str(e)}, status_code=code)


# ------------------------------------------------------------------ Seiten
@app.get("/")
def index():
    return FileResponse(ROOT / "static" / "index.html")


@app.get("/api/meta")
def meta():
    plats = []
    for p in REGISTRY.values():
        d = p.describe()
        if getattr(p, "oauth", False):
            d["oauth"] = True
            d["oauth_ready"] = all(config.get(k) for k in p.keys[:2])
        plats.append(d)
    return {"version": VERSION, "platforms": plats, "settings": config.public_view(),
            "ffmpeg": mediamod.HAS_FFMPEG, "ai": captions.ai_available(),
            "viewports": shots.VIEWPORTS, "limits": captions.LIMITS,
            "studio": {"formats": {k: v[2] for k, v in studio.FORMATS.items()}, "targets": studio.TARGETS, "fonts": list(studio.FONTS)},
            "feedback": {"repo": config.get("FEEDBACK_REPO") or ORIGINAL_REPO, "email": config.get("FEEDBACK_EMAIL") or ""}}


@app.post("/api/settings")
def save_settings(values: dict = Body(...)):
    config.save(values)
    return meta()


@app.post("/api/platforms/{platform}/test")
def test_platform(platform: str):
    """Kleiner Verbindungstest ohne zu posten."""
    import requests
    try:
        if platform in ("mastodon", "pixelfed"):
            p = REGISTRY[platform]
            base, h = p._base()
            d = requests.get(f"{base}/api/v1/accounts/verify_credentials", headers=h, timeout=15)
            d.raise_for_status()
            return {"ok": True, "message": f"angemeldet als @{d.json().get('acct')}"}
        if platform == "bluesky":
            pds = (config.get("BLUESKY_PDS") or "https://bsky.social").rstrip("/")
            r = requests.post(f"{pds}/xrpc/com.atproto.server.createSession", timeout=15,
                              json={"identifier": config.get("BLUESKY_HANDLE"), "password": config.get("BLUESKY_APP_PASSWORD")})
            r.raise_for_status()
            return {"ok": True, "message": f"angemeldet als {r.json().get('handle')}"}
        if platform == "threads":
            r = requests.get("https://graph.threads.net/v1.0/me", timeout=15,
                             params={"fields": "username", "access_token": config.get("THREADS_TOKEN")})
            r.raise_for_status()
            return {"ok": True, "message": f"angemeldet als {r.json().get('username')}"}
        if platform == "instagram":
            host = config.get("IG_API_HOST") or "graph.instagram.com"
            r = requests.get(f"https://{host}/v23.0/{config.get('IG_USER_ID')}", timeout=15,
                             params={"fields": "username", "access_token": config.get("IG_ACCESS_TOKEN")})
            r.raise_for_status()
            return {"ok": True, "message": f"angemeldet als {r.json().get('username')}"}
        if platform == "peertube":
            p = REGISTRY["peertube"]
            h = p.login()
            me = requests.get(f"{p.base}/users/me", headers=h, timeout=15).json()
            ch = ", ".join(c.get("name", "?") for c in me.get("videoChannels") or [])
            return {"ok": True, "message": f"angemeldet als {me.get('username')} · Kanäle: {ch or 'keine'}"}
        if platform == "telegram":
            r = requests.get(f"https://api.telegram.org/bot{config.get('TELEGRAM_BOT_TOKEN')}/getMe", timeout=15)
            r.raise_for_status()
            return {"ok": True, "message": f"Bot @{r.json()['result']['username']}"}
        if platform == "discord":
            r = requests.get(config.get("DISCORD_WEBHOOK_URL"), timeout=15)
            r.raise_for_status()
            return {"ok": True, "message": f"Webhook „{r.json().get('name')}“"}
        if platform == "x":
            r = requests.get("https://api.x.com/2/users/me", auth=REGISTRY["x"]._auth(), timeout=15)
            r.raise_for_status()
            return {"ok": True, "message": f"angemeldet als @{r.json()['data']['username']}"}
    except Exception as e:
        return {"ok": False, "message": str(e)[:300]}
    return {"ok": False, "message": "kein Test verfügbar"}


# ------------------------------------------------------------------ 1. GitHub durchsuchen
@app.post("/api/scan")
def scan(query: str = Body(..., embed=True)):
    try:
        owner, name = github.parse_input(query)
        if not name:
            repos = github.scan_user(owner)
            return {"type": "user", "user": owner, "repos": repos}
        repo = github.repo_info(owner, name)
        try:
            tree = github.repo_tree(owner, name, repo["default_branch"])
        except Exception:
            tree = []        # leeres Repo
        files = github.find_index_files(owner, name, repo["default_branch"], tree)
        pages = github.pages_info(owner, name) if repo["has_pages"] else None

        def inspect(path: str) -> dict:
            try:
                det = langmod.detect_html(github.fetch_file(owner, name, path, repo["default_branch"]))
            except Exception:
                det = {"lang": None, "label": "?", "title": ""}
            return {"path": path, "lang": det.get("lang"), "lang_label": det.get("label"),
                    "title": det.get("title"), "declared": det.get("declared"),
                    "pages_url": github.pages_url_for(path, pages)}
        with ThreadPoolExecutor(6) as ex:
            index = list(ex.map(inspect, files[:12]))
        return {"type": "repo", "repo": repo, "pages": pages, "index_files": index,
                "sitemaps": github.find_sitemaps(tree), "tree": github.browse_tree(tree),
                "tree_truncated": len(tree) > 5000}
    except github.GitHubError as e:
        return err(e, 404)
    except Exception as e:
        return err(e)


@app.post("/api/sitemap")
def sitemap(body: dict = Body(...)):
    """body: {repo: 'owner/name', path?: 'sitemap.xml'} – liest die Sitemap aus dem Repo
    und ordnet jede Adresse (wenn möglich) einer HTML-Datei im Repo zu."""
    try:
        owner, name = github.parse_input(body["repo"])
        repo = github.repo_info(owner, name)
        tree = github.repo_tree(owner, name, repo["default_branch"])
        xml = github.fetch_file(owner, name, body["path"], repo["default_branch"])
        sm = github.parse_sitemap(xml)
        pages = github.pages_info(owner, name) if repo["has_pages"] else None
        out = []
        for loc in sm["locs"]:
            local = github.url_to_path(loc, tree, name)
            if sm["kind"] == "index":
                from urllib.parse import urlparse
                cand = urlparse(loc).path.lstrip("/")
                local = next((t["path"] for t in tree if t["path"] in (cand, cand.split("/", 1)[-1])), None)
            out.append({"loc": loc, "local_path": local})
        return {"kind": sm["kind"], "entries": out, "pages": pages}
    except Exception as e:
        return err(e)


# ------------------------------------------------------------------ 2. Projekt + Screenshots
@app.post("/api/sites")
async def upload_site(files: list[UploadFile] = File(...)):
    """Eigene Webseite ohne GitHub: ZIP, HTML-Dateien oder ganzer Ordner (Dateinamen mit relativen Pfaden)."""
    sid, root = sites.new_site()
    total = 0
    try:
        for f in files:
            async def chunks():
                while c := await f.read(1 << 20):
                    yield c
            data = [c async for c in chunks()]
            total += sites.add_file(root, f.filename or "datei", data)
            if total > sites.MAX_TOTAL:
                raise ValueError("Upload ist größer als 300 MB.")
        return sites.describe(sid)
    except Exception as e:
        shutil.rmtree(sites.SITES / sid, ignore_errors=True)
        return err(e)


def free_meta(m: dict) -> dict:
    """Projekt ohne GitHub: Felder wie bei einem Repo, damit Grafiken/Texte gleich funktionieren."""
    title = (m.get("title") or "").strip() or "Mein Beitrag"
    link = (m.get("link") or "").strip()
    if link and not re.match(r"^https?://", link):
        link = "https://" + link
    tags = [t.strip().lstrip("#") for t in re.split(r"[,\s]+", m.get("tags") or "") if t.strip("# ")]
    return {"kind": "free", "owner": "", "name": title, "full_name": title, "url": link,
            "description": (m.get("description") or "").strip(), "stars": None, "forks": None,
            "language": None, "topics": tags[:10], "avatar": "", "homepage": link, "default_branch": None,
            "has_pages": False, "license": None, "byline": (m.get("byline") or "").strip()}


@app.post("/api/projects")
def create_project(body: dict = Body(...)):
    """GitHub: {repo, sources:[{mode: pages|local|url|github|site, path?, url?, site_id?, label?}]}
       Frei:   {kind:'free', meta:{title, description, link, tags, byline, lang}, sources:[…]}"""
    free = body.get("kind") == "free"
    try:
        if free:
            repo, owner, name = free_meta(body.get("meta") or {}), None, None
        else:
            owner, name = github.parse_input(body["repo"])
            repo = github.repo_info(owner, name)
            repo["kind"] = "github"
    except Exception as e:
        return err(e)
    pid = time.strftime("%Y%m%d-%H%M%S-") + uuid.uuid4().hex[:4]
    (DATA / pid).mkdir(parents=True)
    st = {"id": pid, "kind": "free" if free else "github", "repo": repo, "sources": body.get("sources") or [],
          "items": [], "texts": {}, "short": None, "link": None, "lang": (body.get("meta") or {}).get("lang") or "de",
          "results": None, "created": time.time()}
    PROJECTS[pid] = st
    save_state(pid)

    def work(log):
        out = pdir(pid)
        srcs = st["sources"] if (free or st["sources"]) else [{"path": "index.html", "mode": "local"}]
        local_root = None
        langs = []
        for s in srcs:
            server = None
            try:
                if s.get("mode") in ("pages", "url", "github") and s.get("url"):
                    if not re.match(r"^https?://", s["url"]):
                        log(f"Ungültige Adresse übersprungen: {s['url']}")
                        continue
                    url = s["url"]
                    label = s.get("label") or (f"{s.get('path')} (live)" if s["mode"] == "pages" else s["url"])
                elif s.get("mode") == "site":
                    root = sites.site_root(s["site_id"])
                    page = (root / s["path"]).resolve()
                    if not str(page).startswith(str(root.resolve())) or not page.exists():
                        log(f"{s['path']} nicht gefunden – übersprungen")
                        continue
                    server, base = shots.serve_dir(root)
                    url, label = base + page.relative_to(root.resolve()).as_posix(), s.get("label") or s["path"]
                else:
                    if free:
                        continue
                    if local_root is None:
                        log("Lade Repository herunter …")
                        local_root = github.download_repo(owner, name, repo["default_branch"], out / "repo")
                    page = (local_root / s["path"]).resolve()
                    if not str(page).startswith(str(local_root.resolve())) or not page.exists():
                        log(f"{s['path']} nicht gefunden – übersprungen")
                        continue
                    # Webseiten-Wurzel: docs/, public/ … falls die Datei darin liegt, sonst Repo-Wurzel.
                    first = s["path"].split("/")[0] + "/"
                    site_root = local_root / first if first in github.PREFERRED and "/" in s["path"] else local_root
                    server, base = shots.serve_dir(site_root)
                    rel = page.relative_to(site_root.resolve()).as_posix()
                    url, label = base + rel, s.get("label") or s["path"]
                log(f"Screenshots: {label}")
                items = shots.capture(url, out, label, progress=log)
                add_items(st, items)
                langs += [i.get("lang") for i in items if i.get("lang")]
            except Exception as e:
                log(f"Fehler bei {s.get('label') or s.get('path') or s.get('url')}: {e}")
            finally:
                if server:
                    server.shutdown()
        if local_root and local_root.exists():
            shutil.rmtree(out / "repo", ignore_errors=True)

        if langs:
            st["lang"] = max(set(langs), key=langs.count)
        target = body.get("link_target") or next((s["url"] for s in srcs if s.get("mode") == "pages" and s.get("url")), None) or repo["url"]
        st["link"] = target or None
        if target:
            log("Kürze Link …")
            sl = shortlink.shorten(target)
            st["short"], st["short_service"] = sl["short"], sl["service"]
        log("Erstelle Social-Media-Grafiken …")
        best = pick_card_shot(st["items"])
        add_items(st, cards.render_cards(repo, st["short"] or "", (out / best["file"]) if best else None, out, st["lang"]))
        st["card_shot"] = best["id"] if best else None
        st["texts"] = captions.all_templates(repo, st["short"] or "", st["lang"] if st["lang"] in ("de", "en") else "en")
        log("Fertig.")
    job(pid, "create", work)
    return {"id": pid}


def pick_card_shot(items: list[dict]) -> dict | None:
    """Für die Grafik: bevorzugt lesbarer Desktop-/Tablet-Ausschnitt, sonst Desktop."""
    order = {"good": 0, "ok": 1, "visual": 2, "bad": 3}
    shots_ = [i for i in items if i.get("origin") == "screenshot"]
    if not shots_:
        return None
    vp = {"desktop": 0, "tablet": 1, "mobile": 2}
    return sorted(shots_, key=lambda i: (vp.get(i.get("viewport"), 3), "Ausschnitt" not in i["label"],
                                          order.get(i["readability"]["level"], 4)))[0]


@app.get("/api/projects")
def list_projects():
    out = []
    for f in sorted(DATA.glob("*/project.json"), reverse=True)[:30]:
        try:
            d = json.loads(f.read_text(encoding="utf-8"))
            out.append({"id": d["id"], "repo": d["repo"]["full_name"], "created": d.get("created"),
                        "posted": bool(d.get("results"))})
        except Exception:
            pass
    return out


@app.get("/api/projects/{pid}")
def get_project(pid: str):
    st = load_state(pid)
    # Projekte aus älteren Versionen: Texte für neu hinzugekommene Plattformen ergänzen
    if st.get("texts") is not None and st.get("job", {}).get("status") != "running":
        lang = st.get("lang") if st.get("lang") in ("de", "en") else "en"
        for k in captions.LIMITS:
            if k not in st["texts"]:
                st["texts"][k] = captions.template(k, st["repo"], st.get("short") or "", lang)
    return st


@app.delete("/api/projects/{pid}")
def delete_project(pid: str):
    shutil.rmtree(pdir(pid), ignore_errors=True)
    PROJECTS.pop(pid, None)
    return {"ok": True}


# ------------------------------------------------------------------ 3. Eigene Medien
@app.post("/api/projects/{pid}/upload")
async def upload(pid: str, files: list[UploadFile] = File(...)):
    st = load_state(pid)
    out, added, errors = pdir(pid), [], []
    for f in files:
        kind = mediamod.kind_of(f.filename or "", f.content_type)
        if not kind:
            errors.append(f"{f.filename}: Dateityp nicht unterstützt")
            continue
        ext = Path(f.filename).suffix.lower() or (".jpg" if kind == "image" else ".mp4")
        dest = out / f"up-{uuid.uuid4().hex[:8]}{ext}"
        with open(dest, "wb") as fh:
            while chunk := await f.read(1 << 20):
                fh.write(chunk)
        try:
            item = mediamod.register_upload(dest, kind, out)
            item["label"] = f.filename
            added += add_items(st, [item])
        except Exception as e:
            dest.unlink(missing_ok=True)
            errors.append(f"{f.filename}: {e}")
    save_state(pid)
    return {"added": added, "errors": errors}


@app.delete("/api/projects/{pid}/items/{iid}")
def delete_item(pid: str, iid: str):
    st = load_state(pid)
    st["items"] = [i for i in st["items"] if i["id"] != iid]
    save_state(pid)
    return {"ok": True}


@app.post("/api/projects/{pid}/cards")
def rerender_cards(pid: str, body: dict = Body(...)):
    st = load_state(pid)
    shot = next((i for i in st["items"] if i["id"] == body.get("shot_id")), None)
    if body.get("lang"):
        st["lang"] = body["lang"]
    st["items"] = [i for i in st["items"] if i.get("origin") != "card"]
    new = cards.render_cards(st["repo"], st["short"] or "", (pdir(pid) / shot["file"]) if shot else None, pdir(pid), st["lang"])
    add_items(st, new)
    st["card_shot"] = shot["id"] if shot else None
    save_state(pid)
    return st


@app.post("/api/projects/{pid}/link")
def set_link(pid: str, url: str = Body(..., embed=True)):
    st = load_state(pid)
    sl = shortlink.shorten(url)
    old = st.get("short")
    st["link"], st["short"], st["short_service"] = url, sl["short"], sl["service"]
    if old:
        st["texts"] = {k: v.replace(old, st["short"]) for k, v in st["texts"].items()}
    save_state(pid)
    return st


@app.post("/api/projects/{pid}/texts")
def make_texts(pid: str, body: dict = Body(...)):
    st = load_state(pid)
    lang = body.get("lang") or st.get("lang") or "de"
    if body.get("ai") and captions.ai_available():
        st["texts"] = captions.ai_texts(st["repo"], st["short"] or "", lang)
    elif lang == "both":
        de = captions.all_templates(st["repo"], st["short"] or "", "de")
        en = captions.all_templates(st["repo"], st["short"] or "", "en")
        st["texts"] = {k: de[k] if len(de[k]) + len(en[k]) + 6 > captions.LIMITS[k] else f"{de[k]}\n\n🇬🇧 {en[k]}" for k in de}
    else:
        st["texts"] = captions.all_templates(st["repo"], st["short"] or "", lang)
    save_state(pid)
    return st


# ------------------------------------------------------------------ 4. Veröffentlichen
@app.post("/api/projects/{pid}/publish")
def publish(pid: str, body: dict = Body(...)):
    """body: {platforms: [...], texts: {p: text}, items: [{id, alt}], story_items: [id], dry_run?: bool}"""
    st = load_state(pid)
    by_id = {i["id"]: i for i in st["items"]}

    def to_media(entries) -> list[Media]:
        out = []
        for e in entries:
            it = by_id.get(e["id"] if isinstance(e, dict) else e)
            if not it:
                continue
            alt = (e.get("alt") if isinstance(e, dict) else None) or it.get("alt") or ""
            it["alt"] = alt
            out.append(Media(pdir(pid) / it["file"], it["kind"], alt, it.get("w"), it.get("h"), it.get("format")))
        return out

    media = to_media(body.get("items") or [])
    story = to_media(body.get("story_items") or [])
    if body.get("texts"):
        st["texts"].update(body["texts"])
    work = pdir(pid) / "export"
    work.mkdir(exist_ok=True)
    st["results"] = {}

    def run(log):
        for p_id in body.get("platforms") or []:
            p = REGISTRY.get(p_id)
            if not p:
                continue
            text = (body.get("texts") or {}).get(p_id) or st["texts"].get(p_id, "")
            chosen, warn = p.select(media)
            for w in warn:
                log("⚠ " + w)
            if p.needs_media and not chosen and not (p_id == "instagram" and story):
                st["results"][p_id] = {"ok": False, "message": f"{p.name} braucht mindestens ein Bild/Video"}
                continue
            if len(text) > p.text_limit:
                st["results"][p_id] = {"ok": False, "message": f"Text zu lang ({len(text)}/{p.text_limit})"}
                continue
            opts = {"lang": st.get("lang"), "link": st.get("short"), "full_link": st.get("link"), "title": st["repo"]["name"],
                    "description": st["repo"].get("description", "")}
            wide = next((i for i in st["items"] if i.get("format") == "wide"), None)
            if wide:
                opts["thumb"] = str(pdir(pid) / wide["file"])
            if p_id == "instagram":
                opts["story_media"] = story
            opts["all_media"] = media
            if getattr(p, "manual", False):
                st["results"][p_id] = {"ok": True, "manual": True, "url": p.upload_url, "message": "Paket bereit zum Hochladen von Hand",
                                       "items": [next(i["id"] for i in st["items"] if pdir(pid) / i["file"] == m.path) for m in chosen],
                                       "howto": p.howto}
                continue
            if body.get("dry_run"):
                st["results"][p_id] = {"ok": True, "message": f"Test: {len(chosen)} Medien, {len(text)} Zeichen", "url": None}
                continue
            log(f"→ {p.name} …")
            try:
                r = p.publish(text, chosen, work, opts)
                st["results"][p_id] = {"ok": r.ok, "url": r.url, "message": r.message, **r.extra}
                log(f"✓ {p.name}: {r.message}")
            except Exception as e:
                st["results"][p_id] = {"ok": False, "message": str(e)[:500]}
                log(f"✗ {p.name}: {e}")
            save_state(pid)
    job(pid, "publish", run)
    return {"started": True}


# ------------------------------------------------------------------ Studio
def _items_by_id(st: dict) -> dict:
    return {i["id"]: i for i in st["items"]}


@app.post("/api/projects/{pid}/studio/images")
def studio_images(pid: str, body: dict = Body(...)):
    """body: {fmt: '9:16'|'4:5'|'1:1'|'16:9'|'original', fit, style, items:[{id, layers:[{text,pos,size,…}]}]}"""
    st = load_state(pid)
    by = _items_by_id(st)
    todo = [{"path": pdir(pid) / by[x["id"]]["file"], "layers": x.get("layers") or [], "label": by[x["id"]].get("label", "")}
            for x in body.get("items") or [] if x.get("id") in by and by[x["id"]]["kind"] == "image"]
    if not todo:
        return err(ValueError("Keine Bilder ausgewählt."))
    fmt = body.get("fmt") or "original"
    if fmt != "original" and fmt not in studio.FORMATS:
        return err(ValueError("Unbekanntes Format"))
    try:
        new = add_items(st, studio.text_images(todo, fmt, body.get("style") or {}, pdir(pid), body.get("fit") or "blur"))
    except Exception as e:
        return err(e)
    save_state(pid)
    return {"added": new}


@app.post("/api/projects/{pid}/audio")
async def upload_audio(pid: str, file: UploadFile = File(...)):
    load_state(pid)
    ext = Path(file.filename or "").suffix.lower()
    if ext not in (".mp3", ".m4a", ".aac", ".wav", ".ogg", ".opus", ".flac"):
        return err(ValueError("Bitte eine Audiodatei (MP3, M4A, WAV, OGG, FLAC)."))
    dest = pdir(pid) / f"audio-{uuid.uuid4().hex[:8]}{ext}"
    with open(dest, "wb") as fh:
        while c := await file.read(1 << 20):
            fh.write(c)
    return {"file": dest.name, "name": file.filename}


@app.post("/api/projects/{pid}/studio/video")
def studio_video(pid: str, body: dict = Body(...)):
    """body: {fmt, style, fit, zoom, keep_audio, music, music_volume, outro:{title,text,duration}, slides:[{id, duration, layers}]}"""
    st = load_state(pid)
    by = _items_by_id(st)
    slides = []
    for x in body.get("slides") or []:
        it = by.get(x.get("id"))
        if it:
            slides.append({"path": str(pdir(pid) / it["file"]), "kind": it["kind"], "duration": x.get("duration"),
                           "layers": x.get("layers") or [], "label": it.get("label")})
    if not slides:
        return err(ValueError("Keine Folien ausgewählt."))
    if not mediamod.HAS_FFMPEG:
        return err(ValueError("FFmpeg ist nicht installiert – siehe Anleitung."))
    music = None
    if body.get("music"):
        m = body["music"]
        if not SAFE.match(m) or not (pdir(pid) / m).exists():
            return err(ValueError("Musikdatei nicht gefunden"))
        music = pdir(pid) / m

    def run(log):
        item = studio.render_video(slides, body.get("fmt") or "9:16", body.get("style") or {}, pdir(pid),
                                   music=music, music_volume=float(body.get("music_volume") or 0.35),
                                   keep_audio=body.get("keep_audio", True), zoom=body.get("zoom", True),
                                   fit=body.get("fit") or "blur", outro=body.get("outro"), progress=log)
        add_items(st, [item])
        st["studio_last"] = item["id"]
        for w in item.get("warnings", []):
            log("⚠ " + w)
        log(f"Fertig: {item['label']}")
    job(pid, "studio", run)
    return {"started": True}


# ------------------------------------------------------------------ Export
@app.post("/api/projects/{pid}/export")
def export_zip(pid: str, body: dict = Body(...)):
    """body: {items:[id…], texts:{…}, platform?: id} → ZIP-Datei"""
    from fastapi.responses import Response
    st = load_state(pid)
    by = _items_by_id(st)
    items = [by[i] for i in body.get("items") or [] if i in by]
    plat = None
    if body.get("platform") in REGISTRY:
        p = REGISTRY[body["platform"]]
        plat = {"id": p.id, "name": p.name, "howto": getattr(p, "howto", p.note), "convert": True}
    texts = {**st.get("texts", {}), **(body.get("texts") or {})}
    data = exportmod.build_zip(st, pdir(pid), items, texts, plat)
    name = exportmod.slug(st["repo"]["name"]) + (f"-{plat['id']}" if plat else "") + ".zip"
    return Response(data, media_type="application/zip", headers={"Content-Disposition": f'attachment; filename="{name}"'})


@app.delete("/api/projects")
def delete_all():
    """Alle Projekte, Screenshots, Uploads und hochgeladenen Webseiten löschen (Zugangsdaten bleiben)."""
    n = 0
    for d in DATA.iterdir():
        if d.is_dir():
            shutil.rmtree(d, ignore_errors=True)
            n += 1
    PROJECTS.clear()
    return {"deleted": n}


# ------------------------------------------------------------------ OAuth (LinkedIn, TikTok) – läuft nur lokal
OAUTH_STATE: dict[str, str] = {}


def _redirect(platform: str) -> str:
    return f"http://localhost:{PORT}/oauth/{platform}/callback"


@app.get("/oauth/{platform}/start")
def oauth_start(platform: str):
    from fastapi.responses import RedirectResponse
    from urllib.parse import urlencode
    import secrets as _s
    state = _s.token_urlsafe(16)
    OAUTH_STATE[state] = platform
    if platform == "linkedin":
        q = {"response_type": "code", "client_id": config.get("LINKEDIN_CLIENT_ID"), "redirect_uri": _redirect("linkedin"),
             "state": state, "scope": "openid profile w_member_social"}
        return RedirectResponse("https://www.linkedin.com/oauth/v2/authorization?" + urlencode(q))
    if platform == "tiktok":
        q = {"client_key": config.get("TIKTOK_CLIENT_KEY"), "response_type": "code", "scope": "user.info.basic,video.upload",
             "redirect_uri": _redirect("tiktok"), "state": state}
        return RedirectResponse("https://www.tiktok.com/v2/auth/authorize/?" + urlencode(q))
    raise HTTPException(404)


@app.get("/oauth/{platform}/callback")
def oauth_callback(platform: str, code: str = "", state: str = "", error: str = "", error_description: str = ""):
    import requests
    from fastapi.responses import HTMLResponse
    page = lambda ok, msg: HTMLResponse(f"""<!DOCTYPE html><html lang="de"><meta charset="utf-8"><title>Verbindung</title>
      <link rel="stylesheet" href="/static/style.css"><script src="/static/display.js"></script>
      <main id="main"><section class="step"><h1>{'✅' if ok else '❌'} {html_escape(msg)}</h1>
      <p><a href="/">Zurück zu repo2social</a></p></section></main></html>""", status_code=200 if ok else 400)
    if error or OAUTH_STATE.pop(state, None) != platform:
        return page(False, f"Verbindung abgebrochen: {error_description or error or 'ungültiger Status'}")
    try:
        if platform == "linkedin":
            r = requests.post("https://www.linkedin.com/oauth/v2/accessToken", timeout=20, data={
                "grant_type": "authorization_code", "code": code, "redirect_uri": _redirect("linkedin"),
                "client_id": config.get("LINKEDIN_CLIENT_ID"), "client_secret": config.get("LINKEDIN_CLIENT_SECRET")})
            r.raise_for_status()
            tok = r.json()["access_token"]
            ui = requests.get("https://api.linkedin.com/v2/userinfo", headers={"Authorization": f"Bearer {tok}"}, timeout=20).json()
            config.save({"LINKEDIN_ACCESS_TOKEN": tok, "LINKEDIN_PERSON_URN": f"urn:li:person:{ui.get('sub')}"})
            return page(True, f"LinkedIn verbunden ({ui.get('name', '')})")
        if platform == "tiktok":
            r = requests.post("https://open.tiktokapis.com/v2/oauth/token/", timeout=20, data={
                "client_key": config.get("TIKTOK_CLIENT_KEY"), "client_secret": config.get("TIKTOK_CLIENT_SECRET"),
                "code": code, "grant_type": "authorization_code", "redirect_uri": _redirect("tiktok")})
            r.raise_for_status()
            d = r.json()
            if "access_token" not in d:
                raise RuntimeError(d.get("error_description") or d)
            config.save({"TIKTOK_ACCESS_TOKEN": d["access_token"], "TIKTOK_REFRESH_TOKEN": d.get("refresh_token", ""),
                         "TIKTOK_OPEN_ID": d.get("open_id", ""), "TIKTOK_EXPIRES": str(time.time() + int(d.get("expires_in", 86400)))})
            return page(True, "TikTok verbunden")
    except Exception as e:
        return page(False, f"Fehler: {e}")
    raise HTTPException(404)


def html_escape(s: str) -> str:
    import html as _h
    return _h.escape(str(s))


# ------------------------------------------------------------------ Dateien
@app.get("/files/{pid}/{name}")
def file(pid: str, name: str, download: str = ""):
    if not SAFE.match(name):
        raise HTTPException(400)
    f = pdir(pid) / name
    if not f.exists():
        raise HTTPException(404)
    if download:
        return FileResponse(f, filename=exportmod.slug(download) + f.suffix)
    return FileResponse(f)


@app.get("/about")
def about_page():
    return FileResponse(ROOT / "static" / "about.html")


@app.get("/pub/{tok}/{name}")
def public_file(tok: str, name: str):
    f = hosting.PUBLIC_FILES.get(tok)
    if not f or f.name != name or not f.exists():
        raise HTTPException(404)
    return FileResponse(f)


if __name__ == "__main__":
    import uvicorn
    host = os.environ.get("HOST", "127.0.0.1")   # nur lokal erreichbar
    if os.environ.get("NO_BROWSER") != "1":
        threading.Timer(1.2, lambda: webbrowser.open(f"http://localhost:{PORT}")).start()
    print(f"\n  repo2social läuft auf http://localhost:{PORT}  (Beenden: Strg+C)\n")
    uvicorn.run(app, host=host, port=PORT, log_level="warning")
