"""GitHub: Repos finden, index.html-Dateien suchen, Repo herunterladen."""
from __future__ import annotations

import io
import re
import zipfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import requests

from . import config

API = "https://api.github.com"
SKIP_DIRS = ("node_modules/", "vendor/", "bower_components/", ".git/", "test/", "tests/",
             "__tests__/", "coverage/", "examples/node_modules/")
PREFERRED = ["", "docs/", "public/", "site/", "dist/", "build/", "www/", "web/", "src/"]
MAX_ZIP = 250 * 1024 * 1024


class GitHubError(Exception):
    pass


def headers(raw: bool = False) -> dict:
    h = {"Accept": "application/vnd.github.raw" if raw else "application/vnd.github+json",
         "User-Agent": "repo2social", "X-GitHub-Api-Version": "2022-11-28"}
    tok = config.get("GITHUB_TOKEN")
    if tok:
        h["Authorization"] = f"Bearer {tok}"
    return h


def _get(url: str, **kw) -> requests.Response:
    r = requests.get(url, headers=kw.pop("headers", headers()), timeout=kw.pop("timeout", 25), **kw)
    if r.status_code == 403 and "rate limit" in r.text.lower():
        raise GitHubError("GitHub-Limit erreicht. Trage in den Einstellungen ein GitHub-Token ein (5000 statt 60 Anfragen/Stunde).")
    if r.status_code == 404:
        raise GitHubError("Nicht gefunden (Tippfehler oder privates Repo ohne Token?)")
    r.raise_for_status()
    return r


def parse_input(text: str) -> tuple[str, str | None]:
    """'owner', 'owner/repo', 'https://github.com/owner[/repo]', 'owner.github.io/repo'"""
    t = text.strip().rstrip("/")
    m = re.match(r"^https?://([\w-]+)\.github\.io(?:/([\w.-]+))?", t)
    if m:
        return m.group(1), m.group(2) or f"{m.group(1)}.github.io"
    t = re.sub(r"^(https?://)?(www\.)?github\.com/", "", t)
    t = re.sub(r"\.git$", "", t)
    parts = [p for p in t.split("/") if p]
    if not parts or not re.match(r"^[\w.-]+$", parts[0]):
        raise GitHubError("Bitte einen GitHub-Benutzernamen oder Repo-Link eingeben.")
    return parts[0], (parts[1] if len(parts) > 1 else None)


def repo_info(owner: str, name: str) -> dict:
    d = _get(f"{API}/repos/{owner}/{name}").json()
    return {
        "owner": d["owner"]["login"], "name": d["name"], "full_name": d["full_name"],
        "url": d["html_url"], "description": d.get("description") or "",
        "stars": d.get("stargazers_count", 0), "forks": d.get("forks_count", 0),
        "language": d.get("language"), "topics": d.get("topics") or [],
        "avatar": d["owner"].get("avatar_url", ""), "homepage": d.get("homepage") or "",
        "default_branch": d.get("default_branch", "main"), "has_pages": d.get("has_pages", False),
        "license": (d.get("license") or {}).get("spdx_id"), "size_kb": d.get("size", 0),
        "fork": d.get("fork", False), "archived": d.get("archived", False),
        "pushed_at": d.get("pushed_at"),
    }


_tree_cache: dict[str, tuple[float, list[dict]]] = {}


def repo_tree(owner: str, name: str, branch: str) -> list[dict]:
    """Alle Dateien/Ordner des Repos (eine einzige API-Anfrage, 5 Min. zwischengespeichert)."""
    import time
    key = f"{owner}/{name}@{branch}"
    hit = _tree_cache.get(key)
    if hit and time.time() - hit[0] < 300:
        return hit[1]
    d = _get(f"{API}/repos/{owner}/{name}/git/trees/{branch}?recursive=1").json()
    tree = [{"path": t["path"], "type": "dir" if t["type"] == "tree" else "file", "size": t.get("size")}
            for t in d.get("tree", []) if t.get("type") in ("tree", "blob")]
    _tree_cache[key] = (time.time(), tree)
    return tree


def browse_tree(tree: list[dict], limit: int = 5000) -> list[dict]:
    """Für den Ordner-Browser: alle Ordner + Dateien, die man sinnvoll anzeigen kann."""
    show = re.compile(r"\.(html?|xml|md|svg|png|jpe?g|gif|webp|pdf|txt)$", re.I)
    out = [t for t in tree if not any(s in t["path"] + "/" for s in SKIP_DIRS)
           and (t["type"] == "dir" or show.search(t["path"]))]
    return out[:limit]


def find_sitemaps(tree: list[dict]) -> list[str]:
    return [t["path"] for t in tree if t["type"] == "file" and re.search(r"(^|/)sitemap[\w-]*\.xml$", t["path"], re.I)
            and not any(s in t["path"] + "/" for s in SKIP_DIRS)][:20]


def parse_sitemap(xml: str) -> dict:
    """<urlset> → Seiten, <sitemapindex> → weitere Sitemaps."""
    import xml.etree.ElementTree as ET
    try:
        root = ET.fromstring(xml.encode("utf-8") if isinstance(xml, str) else xml)
    except ET.ParseError as e:
        raise GitHubError(f"sitemap.xml ist kein gültiges XML: {e}")
    tag = root.tag.split("}")[-1]
    locs = [el.text.strip() for el in root.iter() if el.tag.split("}")[-1] == "loc" and el.text]
    return {"kind": "index" if tag == "sitemapindex" else "urls", "locs": locs[:500]}


def url_to_path(url: str, tree: list[dict], repo_name: str) -> str | None:
    """https://domain/blog/ → passende Datei im Repo (blog/index.html, blog.html, docs/blog/index.html …)."""
    from urllib.parse import urlparse, unquote
    files = {t["path"] for t in tree if t["type"] == "file"}
    p = unquote(urlparse(url).path).lstrip("/")
    variants = [p]
    if p.startswith(repo_name + "/"):            # Projektseiten: user.github.io/<repo>/…
        variants.append(p[len(repo_name) + 1:])
    elif p == repo_name:
        variants.append("")
    for v in variants:
        v = v.rstrip("/")
        cands = [f"{v}/index.html", f"{v}.html", v] if v else ["index.html"]
        for pre in PREFERRED:
            for c in cands:
                c = (pre + c).lstrip("/")
                if c in files and c.lower().endswith((".html", ".htm")):
                    return c
    return None


def find_index_files(owner: str, name: str, branch: str, tree: list[dict] | None = None) -> list[str]:
    tree = tree if tree is not None else repo_tree(owner, name, branch)
    paths = [t["path"] for t in tree
             if t["type"] == "file" and re.search(r"(^|/)index(\.[a-z]{2}(-[A-Z]{2})?|[_-](de|en))?\.html?$", t["path"], re.I)]
    paths = [p for p in paths if not any(s in p + "/" for s in SKIP_DIRS)]

    def rank(p: str) -> tuple:
        d = p.rsplit("/", 1)[0] + "/" if "/" in p else ""
        pref = PREFERRED.index(d) if d in PREFERRED else len(PREFERRED)
        return (pref, p.count("/"), p)
    return sorted(paths, key=rank)[:25]


def pages_info(owner: str, name: str) -> dict | None:
    try:
        d = _get(f"{API}/repos/{owner}/{name}/pages").json()
        return {"url": d.get("html_url"), "path": (d.get("source") or {}).get("path", "/"),
                "branch": (d.get("source") or {}).get("branch")}
    except Exception:
        return None


def pages_url_for(index_path: str, pages: dict | None) -> str | None:
    if not pages or not pages.get("url"):
        return None
    src = (pages.get("path") or "/").strip("/")
    p = index_path
    if src:
        if not p.startswith(src + "/"):
            return None
        p = p[len(src) + 1:]
    base = pages["url"].rstrip("/") + "/"
    return base + (p if not p.endswith("index.html") else p[: -len("index.html")])


def fetch_file(owner: str, name: str, path: str, ref: str) -> str:
    r = _get(f"{API}/repos/{owner}/{name}/contents/{path}?ref={ref}", headers=headers(raw=True))
    return r.text


def list_user_repos(user: str, limit: int = 60) -> list[dict]:
    repos, page = [], 1
    while len(repos) < limit:
        batch = _get(f"{API}/users/{user}/repos?per_page=100&sort=pushed&page={page}").json()
        if not batch:
            break
        repos += batch
        page += 1
        if len(batch) < 100:
            break
    return repos[:limit]


def scan_user(user: str) -> list[dict]:
    """Alle (öffentlichen) Repos eines Nutzers nach index.html durchsuchen."""
    raw = list_user_repos(user)

    def check(d: dict) -> dict | None:
        files, sitemaps = [], []
        try:
            tree = repo_tree(d["owner"]["login"], d["name"], d.get("default_branch", "main"))
            files = find_index_files(d["owner"]["login"], d["name"], d.get("default_branch", "main"), tree)
            sitemaps = find_sitemaps(tree)
        except Exception:
            pass
        return {"sitemaps": sitemaps,"full_name": d["full_name"], "name": d["name"], "owner": d["owner"]["login"],
                "description": d.get("description") or "", "stars": d.get("stargazers_count", 0),
                "has_pages": d.get("has_pages", False), "fork": d.get("fork", False),
                "pushed_at": d.get("pushed_at"), "index_files": files}

    with ThreadPoolExecutor(8) as ex:
        found = [r for r in ex.map(check, raw) if r]
    return found


def download_repo(owner: str, name: str, ref: str, dest: Path) -> Path:
    """Lädt das Repo als ZIP und entpackt es sicher nach dest. Gibt den Wurzelordner zurück."""
    r = requests.get(f"{API}/repos/{owner}/{name}/zipball/{ref}", headers=headers(), timeout=120, stream=True)
    r.raise_for_status()
    buf = io.BytesIO()
    for chunk in r.iter_content(1 << 20):
        buf.write(chunk)
        if buf.tell() > MAX_ZIP:
            raise GitHubError("Repo ist größer als 250 MB – bitte GitHub-Pages-Variante nutzen.")
    dest.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(buf) as z:
        root_resolved = dest.resolve()
        for m in z.infolist():
            target = (dest / m.filename).resolve()
            if not str(target).startswith(str(root_resolved)):
                continue  # Schutz vor "Zip Slip"
            z.extract(m, dest)
        top = z.namelist()[0].split("/")[0]
    return dest / top
