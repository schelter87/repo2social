"""Einstellungen: liegen lokal in config.json (wird nie committet).
Umgebungsvariablen gleichen Namens haben Vorrang (praktisch für Server/CI)."""
from __future__ import annotations

import json
import os
import threading
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CONFIG_FILE = ROOT / "config.json"
DATA_DIR = ROOT / "data"
DATA_DIR.mkdir(exist_ok=True)
_lock = threading.Lock()

# Alle Felder, die die Oberfläche anzeigt: (Schlüssel, Bezeichnung, geheim?, Hinweis)
FIELDS: dict[str, list[tuple[str, str, bool, str]]] = {
    "github": [
        ("GITHUB_TOKEN", "GitHub-Token", True, "Fine-grained, nur Lesen reicht. Mit Schreibrecht auf ASSETS_REPO, falls Bilder dort gehostet werden. Ohne Token: 60 Anfragen/Stunde."),
    ],
    "mastodon": [
        ("MASTODON_INSTANCE", "Instanz-URL", False, "z. B. https://mastodon.social – funktioniert auch mit Pixelfed, GoToSocial, Akkoma"),
        ("MASTODON_TOKEN", "Access-Token", True, "Einstellungen → Entwicklung → Neue Anwendung, Rechte: write:media write:statuses"),
    ],
    "pixelfed": [
        ("PIXELFED_INSTANCE", "Instanz-URL", False, "z. B. https://pixelfed.social"),
        ("PIXELFED_TOKEN", "Access-Token", True, "Einstellungen → Anwendungen → Persönlicher Zugangstoken"),
    ],
    "bluesky": [
        ("BLUESKY_HANDLE", "Handle", False, "z. B. name.bsky.social"),
        ("BLUESKY_APP_PASSWORD", "App-Passwort", True, "Einstellungen → Datenschutz & Sicherheit → App-Passwörter (NICHT dein Login-Passwort)"),
        ("BLUESKY_PDS", "PDS (optional)", False, "Standard: https://bsky.social"),
    ],
    "lemmy": [
        ("LEMMY_INSTANCE", "Instanz-URL", False, "z. B. https://feddit.org oder https://lemmy.world"),
        ("LEMMY_USER", "Benutzername", False, ""),
        ("LEMMY_PASSWORD", "Passwort", True, "Lemmy hat keine App-Passwörter. Tipp: eigenes Konto nur für Ankündigungen. Mit 2-Faktor geht der Login per API nicht."),
        ("LEMMY_COMMUNITIES", "Communities", False, "kommagetrennt, z. B. opensource@lemmy.ml, programmierung@feddit.org"),
    ],
    "peertube": [
        ("PEERTUBE_INSTANCE", "Instanz-URL", False, "z. B. https://tube.tchncs.de – Liste offener Instanzen: joinpeertube.org"),
        ("PEERTUBE_USER", "Benutzername", False, ""),
        ("PEERTUBE_PASSWORD", "Passwort", True, "Mit Zwei-Faktor-Anmeldung geht der Login per Schnittstelle nicht – Tipp: eigenes Konto für Uploads"),
        ("PEERTUBE_CHANNEL", "Kanal (optional)", False, "Name des Kanals, z. B. mein_kanal. Leer = erster Kanal"),
        ("PEERTUBE_PRIVACY", "Sichtbarkeit", False, "public (öffentlich, Standard), unlisted (nur mit Link), private, internal"),
        ("PEERTUBE_LICENCE", "Lizenz der Videos (optional)", False, "cc-by, cc-by-sa, cc-by-nd, cc-by-nc, cc-by-nc-sa, cc-by-nc-nd oder cc0"),
    ],
    "misskey": [
        ("MISSKEY_INSTANCE", "Instanz-URL", False, "z. B. https://misskey.io"),
        ("MISSKEY_TOKEN", "Zugangstoken", True, "Einstellungen → API → Zugangstoken erstellen (Notizen + Drive schreiben)"),
    ],
    "linkedin": [
        ("LINKEDIN_CLIENT_ID", "Client ID", False, "developer.linkedin.com → App erstellen → Produkte: „Share on LinkedIn“ + „Sign In with LinkedIn using OpenID Connect“"),
        ("LINKEDIN_CLIENT_SECRET", "Client Secret", True, "Als Redirect-URL in der LinkedIn-App eintragen: http://localhost:8787/oauth/linkedin/callback"),
        ("LINKEDIN_ACCESS_TOKEN", "Access-Token", True, "Wird automatisch über „Mit LinkedIn verbinden“ gesetzt (60 Tage gültig)"),
        ("LINKEDIN_VERSION", "API-Version (optional)", False, "JJJJMM, Standard: automatisch"),
    ],
    "tiktok": [
        ("TIKTOK_CLIENT_KEY", "Client Key", False, "developers.tiktok.com → App mit „Login Kit“ + „Content Posting API“ (Upload)"),
        ("TIKTOK_CLIENT_SECRET", "Client Secret", True, "Redirect-URL: http://localhost:8787/oauth/tiktok/callback · Bereiche: user.info.basic, video.upload"),
        ("TIKTOK_ACCESS_TOKEN", "Access-Token", True, "Wird automatisch über „Mit TikTok verbinden“ gesetzt"),
    ],
    "threads": [
        ("THREADS_USER_ID", "Threads-User-ID", False, ""),
        ("THREADS_TOKEN", "Access-Token", True, "Meta-App mit threads_basic + threads_content_publish"),
    ],
    "instagram": [
        ("IG_USER_ID", "Instagram-User-ID", False, "Nur Business-/Creator-Konten"),
        ("IG_ACCESS_TOKEN", "Access-Token", True, "instagram_business_basic + instagram_business_content_publish"),
        ("IG_API_HOST", "API-Host (optional)", False, "graph.instagram.com (Standard) oder graph.facebook.com"),
    ],
    "x": [
        ("X_API_KEY", "API Key", True, "Kostenpflichtig: X berechnet pro Beitrag, mit Link deutlich teurer"),
        ("X_API_SECRET", "API Secret", True, ""),
        ("X_ACCESS_TOKEN", "Access Token", True, "Mit Lese- und Schreibrecht erzeugen"),
        ("X_ACCESS_SECRET", "Access Token Secret", True, ""),
    ],
    "telegram": [
        ("TELEGRAM_BOT_TOKEN", "Bot-Token", True, "Von @BotFather"),
        ("TELEGRAM_CHAT_ID", "Kanal/Chat", False, "@meinkanal oder numerische ID; Bot muss Admin im Kanal sein"),
    ],
    "discord": [
        ("DISCORD_WEBHOOK_URL", "Webhook-URL", True, "Kanal → Bearbeiten → Integrationen → Webhooks"),
    ],
    "hosting": [
        ("HOSTING_MODE", "Bild-Hosting für Threads/Instagram", False, "github = Branch in einem öffentlichen Repo | self = diese App über einen Tunnel (z. B. cloudflared)"),
        ("ASSETS_REPO", "Öffentliches Repo für Medien", False, "owner/repo – Token braucht Schreibrecht"),
        ("ASSETS_BRANCH", "Branch", False, "Standard: social-assets"),
        ("ASSETS_PUBLIC_BASE", "Eigene Basis-URL (optional)", False, "z. B. GitHub Pages des Asset-Repos: https://name.github.io/assets – liefert Videos mit korrektem Dateityp"),
        ("PUBLIC_BASE_URL", "Tunnel-URL (Modus self)", False, "z. B. https://xyz.trycloudflare.com"),
    ],
    "shortlink": [
        ("SHLINK_URL", "Shlink-Server (Open Source)", False, "z. B. https://s.deinedomain.de"),
        ("SHLINK_API_KEY", "Shlink API-Key", True, ""),
        ("YOURLS_URL", "YOURLS-Server (Open Source)", False, "z. B. https://deinedomain.de/yourls-api.php"),
        ("YOURLS_SIGNATURE", "YOURLS Signatur", True, ""),
        ("BITLY_TOKEN", "Bitly-Token (nicht Open Source)", True, "Ohne alles wird is.gd genutzt"),
    ],
    "feedback": [
        ("FEEDBACK_REPO", "GitHub-Repo für Feedback", False, "owner/repo – dorthin führt der Knopf „Feedback auf GitHub“. Standard: das Original-Projekt"),
        ("FEEDBACK_EMAIL", "E-Mail für Feedback (optional)", False, "für Menschen ohne GitHub-Konto"),
    ],
    "ai": [
        ("OLLAMA_URL", "Ollama (lokal, Open Source)", False, "z. B. http://localhost:11434"),
        ("OLLAMA_MODEL", "Ollama-Modell", False, "z. B. llama3.1 oder mistral"),
        ("ANTHROPIC_API_KEY", "Anthropic API-Key (optional)", True, "Claude für Texte"),
    ],
}

INTERNAL = {"LINKEDIN_PERSON_URN", "TIKTOK_REFRESH_TOKEN", "TIKTOK_EXPIRES", "TIKTOK_OPEN_ID"}
ALL_KEYS = {k for group in FIELDS.values() for k, *_ in group} | INTERNAL
SECRET_KEYS = {k for group in FIELDS.values() for k, _, secret, _ in group if secret}


def _read() -> dict:
    if CONFIG_FILE.exists():
        try:
            return json.loads(CONFIG_FILE.read_text(encoding="utf-8"))
        except Exception:
            return {}
    return {}


def get(key: str, default: str | None = None) -> str | None:
    v = os.environ.get(key)
    if v:
        return v
    v = _read().get(key)
    return v if v not in (None, "") else default


def save(values: dict) -> None:
    with _lock:
        cfg = _read()
        for k, v in values.items():
            if k not in ALL_KEYS:
                continue
            v = (v or "").strip()
            if k in SECRET_KEYS and v == "":
                continue          # leeres Geheimfeld = alten Wert behalten
            if v == "__delete__":
                cfg.pop(k, None)
            else:
                cfg[k] = v
        CONFIG_FILE.write_text(json.dumps(cfg, indent=2), encoding="utf-8")
        try:
            os.chmod(CONFIG_FILE, 0o600)
        except Exception:
            pass


def public_view() -> dict:
    """Für die Oberfläche: Geheimnisse nie im Klartext zurückgeben."""
    out = {}
    for group, fields in FIELDS.items():
        out[group] = []
        for key, label, secret, hint in fields:
            val = get(key)
            out[group].append({
                "key": key, "label": label, "secret": secret, "hint": hint,
                "value": ("" if secret else (val or "")),
                "is_set": bool(val),
                "from_env": bool(os.environ.get(key)),
            })
    return out
