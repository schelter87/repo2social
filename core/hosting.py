"""Öffentliche URLs für Medien. Threads und Instagram laden Bilder/Videos selbst
von einer öffentlichen Adresse – ein direkter Upload ist bei Meta nicht vorgesehen.

Modus "github": Datei in einen Branch eines öffentlichen Repos pushen.
Modus "self":   Diese App liefert die Datei selbst aus, erreichbar über einen Tunnel
                (z. B. `cloudflared tunnel --url http://localhost:8787`, Apache-2.0).
"""
from __future__ import annotations

import base64
import secrets
import time
from pathlib import Path

import requests

from . import config, github

# Für Modus "self": zufälliges Token → Datei. Nur diese Dateien sind öffentlich abrufbar.
PUBLIC_FILES: dict[str, Path] = {}


def public_url(path: Path) -> str:
    mode = (config.get("HOSTING_MODE") or "github").lower()
    if mode == "self":
        base = config.get("PUBLIC_BASE_URL")
        if not base:
            raise RuntimeError("Hosting-Modus 'self' braucht eine Tunnel-URL (Einstellungen → Hosting).")
        tok = secrets.token_urlsafe(16)
        PUBLIC_FILES[tok] = path
        return f"{base.rstrip('/')}/pub/{tok}/{path.name}"

    repo = config.get("ASSETS_REPO")
    if not repo or not config.get("GITHUB_TOKEN"):
        raise RuntimeError("Für Threads/Instagram: in den Einstellungen ASSETS_REPO + GitHub-Token (mit Schreibrecht) "
                           "eintragen oder Hosting-Modus 'self' nutzen.")
    branch = config.get("ASSETS_BRANCH") or "social-assets"
    h = github.headers()
    api = f"{github.API}/repos/{repo}"
    if requests.get(f"{api}/branches/{branch}", headers=h, timeout=20).status_code == 404:
        default = requests.get(api, headers=h, timeout=20).json()["default_branch"]
        sha = requests.get(f"{api}/git/ref/heads/{default}", headers=h, timeout=20).json()["object"]["sha"]
        requests.post(f"{api}/git/refs", headers=h, json={"ref": f"refs/heads/{branch}", "sha": sha},
                      timeout=20).raise_for_status()
    rel = f"media/{time.strftime('%Y/%m')}/{secrets.token_hex(4)}-{path.name}"
    r = requests.put(f"{api}/contents/{rel}", headers=h, timeout=300, json={
        "message": f"repo2social: {path.name}", "branch": branch,
        "content": base64.b64encode(path.read_bytes()).decode()})
    r.raise_for_status()
    base = config.get("ASSETS_PUBLIC_BASE")
    url = f"{base.rstrip('/')}/{rel}" if base else f"https://raw.githubusercontent.com/{repo}/{branch}/{rel}"
    for _ in range(20):            # warten, bis die Datei wirklich abrufbar ist
        try:
            if requests.head(url, timeout=10, allow_redirects=True).status_code == 200:
                break
        except Exception:
            pass
        time.sleep(3)
    return url
