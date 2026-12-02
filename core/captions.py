"""Texte pro Plattform: Vorlage (immer verfügbar) oder KI (Ollama lokal / Anthropic optional)."""
from __future__ import annotations

import re

import requests

from . import config, github

LIMITS = {"mastodon": 500, "pixelfed": 500, "bluesky": 300, "threads": 500, "instagram": 2200,
          "x": 280, "telegram": 1024, "discord": 2000, "lemmy": 10000, "peertube": 10000, "misskey": 3000, "linkedin": 3000,
          "tiktok": 2200, "twitch": 300, "xing": 3000, "youtube": 5000, "reddit": 10000, "facebook": 5000,
          "pinterest": 500, "whatsapp": 1000}

T = {
    "de": {"new": "Neu auf GitHub", "stars": "Sterne", "bio": "Link auch in der Bio", "code": "Code & Demo"},
    "en": {"new": "New on GitHub", "stars": "stars", "bio": "link in bio", "code": "Code & demo"},
}


def _tags(repo: dict, n: int) -> list[str]:
    tags = []
    if repo.get("language"):
        tags.append("#" + re.sub(r"\W", "", repo["language"]))
    tags += ["#" + re.sub(r"\W", "", t.lstrip("#").title().replace("-", "")) for t in (repo.get("topics") or []) if t.strip("# ")]
    if repo.get("kind", "github") == "github":
        tags += ["#OpenSource", "#GitHub", "#WebDev"]
    return list(dict.fromkeys(tags))[:n]


def template(platform: str, repo: dict, short: str, lang: str) -> str:
    t = dict(T.get(lang, T["en"]))
    if repo.get("kind", "github") != "github":       # freier Beitrag: keine GitHub-Floskeln, keine Sterne
        t["new"] = "Neu" if lang == "de" else "New"
        repo = {**repo, "stars": None}
    link = short or ""
    desc = repo.get("description") or ""
    name = repo["name"]
    stars = repo.get("stars", 0)
    if platform == "x":
        body = f"🚀 {name}: {desc}"
        tags = " ".join(_tags(repo, 2))
        tail = f"\n\n{link}\n{tags}"
        room = 280 - (2 + 23 + 1 + len(tags))     # X zählt jeden Link als 23 Zeichen
        return (body if len(body) <= room else body[: room - 1] + "…") + tail
    if platform == "bluesky":
        tail = f"\n\n🔗 {link}\n" + " ".join(_tags(repo, 3))
        body = f"🚀 {name} – {desc}"
        room = 300 - len(tail)
        return (body[: room - 1] + "…" if len(body) > room else body) + tail
    if platform == "instagram":
        link_txt = link.replace("https://", "")
        star = f"⭐ {stars} {t['stars']}" if stars is not None else ""
        lang_s = repo.get("language") or ""
        meta = " · ".join(x for x in (star, lang_s) if x)
        return (f"🚀 {name}\n\n{desc}" + (f"\n\n{meta}" if meta else "")
                + (f"\n\n🔗 {link_txt} ({t['bio']})" if link_txt else "") + "\n\n" + " ".join(_tags(repo, 12)))
    if platform == "discord":
        return f"**🚀 {name}**\n{desc}" + (f"\n⭐ {stars}" if stars is not None else "") + (f"\n🔗 {link}" if link else "")
    if platform == "telegram":
        return (f"🚀 {name}\n\n{desc}" + (f"\n\n⭐ {stars} {t['stars']}" if stars is not None else "")
                + (f"\n🔗 {link}" if link else "") + "\n\n" + " ".join(_tags(repo, 5)))
    # mastodon, pixelfed, threads
    if platform == "lemmy":            # erste Zeile = Titel; Lemmy mag keine Kurzlinks → voller Link
        full = repo.get("url") or link
        return f"{name} – {desc}"[:190] + "\n\n" + desc + (f"\n\n{full}" if full else "")
    if platform == "peertube":         # erste Zeile = Videotitel, Hashtags = Schlagwörter
        full = repo.get("url") or link
        return (f"{name} – {desc}"[:118] + "\n\n" + desc + (f"\n\n🔗 {full}" if full else "")
                + "\n\n" + " ".join(_tags(repo, 5)))
    if platform == "linkedin":
        return (f"🚀 {name}\n\n{desc}" + (f"\n\n🔗 {link}" if link else "") + "\n\n" + " ".join(_tags(repo, 5)))
    text = (f"🚀 {t['new']}: {name}\n\n{desc}" + (f"\n\n⭐ {stars} {t['stars']}" if stars is not None else "")
            + ((("\n" if stars is not None else "\n\n") + f"🔗 {link}") if link else "") + "\n\n" + " ".join(_tags(repo, 6)))
    lim = LIMITS.get(platform, 500)
    return text if len(text) <= lim else text[: lim - 1] + "…"


def all_templates(repo: dict, short: str, lang: str) -> dict:
    return {p: template(p, repo, short, lang) for p in LIMITS}


def ai_available() -> str | None:
    if config.get("OLLAMA_URL"):
        return "Ollama"
    if config.get("ANTHROPIC_API_KEY"):
        return "Claude"
    return None


def ai_texts(repo: dict, short: str, lang: str) -> dict:
    readme = ""
    try:
        readme = github.fetch_file(repo["owner"], repo["name"], "README.md", repo["default_branch"])[:5000]
    except Exception:
        pass
    lang_name = {"de": "Deutsch", "en": "Englisch", "both": "Deutsch und darunter Englisch"}.get(lang, "Deutsch")
    out = {}
    for p, lim in LIMITS.items():
        extra = "X zählt Links als 23 Zeichen. " if p == "x" else ""
        prompt = (f"Schreibe einen {p}-Beitrag auf {lang_name} für dieses GitHub-Projekt. Höchstens {lim} Zeichen "
                  f"inklusive Link und Hashtags. {extra}Locker, konkret, kein Marketing-Blabla, 1–3 Emojis, "
                  f"passende Hashtags am Ende. Füge genau diesen Link ein: {short}. Gib NUR den Beitragstext aus.\n\n"
                  f"Name: {repo['name']}\nBeschreibung: {repo.get('description')}\nSprache: {repo.get('language')}\n"
                  f"Topics: {', '.join(repo.get('topics') or [])}\n\nREADME:\n{readme}")
        txt = _ask(prompt)
        out[p] = (txt or template(p, repo, short, "de" if lang != "en" else "en")).strip()
    return out


def _ask(prompt: str) -> str | None:
    try:
        if config.get("OLLAMA_URL"):
            r = requests.post(config.get("OLLAMA_URL").rstrip("/") + "/api/generate", timeout=180, json={
                "model": config.get("OLLAMA_MODEL") or "llama3.1", "prompt": prompt, "stream": False})
            r.raise_for_status()
            return r.json().get("response")
        if config.get("ANTHROPIC_API_KEY"):
            r = requests.post("https://api.anthropic.com/v1/messages", timeout=90, headers={
                "x-api-key": config.get("ANTHROPIC_API_KEY"), "anthropic-version": "2023-06-01"},
                json={"model": "claude-sonnet-5-5", "max_tokens": 900, "messages": [{"role": "user", "content": prompt}]})
            r.raise_for_status()
            return "".join(b.get("text", "") for b in r.json()["content"])
    except Exception:
        return None
    return None
