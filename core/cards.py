"""Fertige Social-Media-Grafiken (Beitrag 4:5, Story 9:16, Querformat 16:9)."""
from __future__ import annotations

import base64
import html
import mimetypes
import uuid
from pathlib import Path

import requests

from .config import ROOT

TPL = (ROOT / "templates" / "card.html").read_text(encoding="utf-8")
TPL_WIDE = (ROOT / "templates" / "card_wide.html").read_text(encoding="utf-8")

LANG_COLORS = {
    "Python": "#3572A5", "JavaScript": "#f1e05a", "TypeScript": "#3178c6", "Go": "#00ADD8",
    "Rust": "#dea584", "Java": "#b07219", "C++": "#f34b7d", "C": "#555555", "C#": "#178600",
    "Ruby": "#701516", "PHP": "#4F5D95", "Swift": "#F05138", "Kotlin": "#A97BFF", "Dart": "#00B4AB",
    "HTML": "#e34c26", "CSS": "#663399", "Shell": "#89e051", "Vue": "#41b883", "Svelte": "#ff3e00",
}
FORMATS = {
    "feed": {"w": 1080, "h": 1350, "label": "Beitrag 4:5"},
    "story": {"w": 1080, "h": 1920, "label": "Story 9:16"},
    "wide": {"w": 1200, "h": 675, "label": "Querformat 16:9"},
}
HINT = {
    "de": {"feed": "Link in Bio · Code auf GitHub", "story": "Link in der Bio"},
    "en": {"feed": "Link in bio · Code on GitHub", "story": "Link in bio"},
}


def human(n: int) -> str:
    return f"{n/1000:.1f}k".replace(".0k", "k") if n >= 1000 else str(n)


def _data_uri(path: Path | None) -> str:
    if not path or not path.exists():
        return ""
    mime = mimetypes.guess_type(path.name)[0] or "image/png"
    return f"data:{mime};base64," + base64.b64encode(path.read_bytes()).decode()


_avatar_cache: dict[str, str] = {}


def avatar_uri(url: str) -> str:
    if not url:
        return ""
    if url not in _avatar_cache:
        try:
            r = requests.get(url, timeout=15)
            r.raise_for_status()
            _avatar_cache[url] = f"data:{r.headers.get('content-type', 'image/png')};base64," + base64.b64encode(r.content).decode()
        except Exception:
            _avatar_cache[url] = ""
    return _avatar_cache[url]


def build_html(repo: dict, short: str, shot: Path | None, fmt: str, lang: str = "de") -> str:
    story, wide = fmt == "story", fmt == "wide"
    accent = LANG_COLORS.get(repo.get("language") or "", "#a371f7")
    chips = []
    is_gh = repo.get("kind", "github") == "github"
    if repo.get("language"):
        chips.append(f'<div class="chip"><span class="dot"></span>{html.escape(repo["language"])}</div>')
    if is_gh and repo.get("stars") is not None:
        chips.append(f'<div class="chip">★ {human(repo.get("stars", 0))}</div>')
    if is_gh and not wide and repo.get("forks") is not None:
        chips.append(f'<div class="chip">⑂ {human(repo.get("forks", 0))}</div>')
    for t in (repo.get("topics") or [])[: 2 if story else 1]:
        chips.append(f'<div class="chip">#{html.escape(t)}</div>')

    pretty_repo = (repo.get("url") or "").replace("https://", "").replace("http://", "")
    if wide:
        shot_block = '<div class="shot"></div>' if shot else ""
    elif shot:
        shot_block = ('<div class="shot"><div class="bar"><i style="background:#ff5f57"></i>'
                      '<i style="background:#febc2e"></i><i style="background:#28c840"></i>'
                      f'<span>{html.escape(pretty_repo)}</span></div><div class="img"></div></div>')
    else:
        shot_block = '<div style="flex:1"></div>'

    n = len(repo["name"])
    if wide:
        title = 64 if n <= 14 else 52 if n <= 22 else 40
    else:
        title = (120 if n <= 12 else 96 if n <= 20 else 72) + (10 if story else 0)
    avatar = avatar_uri(repo.get("avatar", ""))
    vals = {
        "W": FORMATS[fmt]["w"], "H": FORMATS[fmt]["h"],
        "PAD": 72, "PAD_TOP": 190 if story else 72, "PAD_BOTTOM": 260 if story else 64,
        "GAP": 34 if story else 26, "GAP_HALF": 14, "TITLE_SIZE": title,
        "DESC_SIZE": 38 if story else 34, "DESC_MAX": 160 if story else 140,
        "LINK_SIZE": 46 if story else 40, "ACCENT": accent,
        "AVATAR_IMG": f'<img src="{html.escape(avatar, quote=True)}" alt="">' if avatar else "",
        "OWNER_LINE": (f'github.com/<b>{html.escape(repo["owner"])}</b>' if is_gh
                       else html.escape(repo.get("byline") or pretty_repo.split("/")[0])),
        "NAME": html.escape(repo["name"]),
        "DESCRIPTION": html.escape(repo.get("description") or ""), "CHIPS": "".join(chips),
        "SHOT_BLOCK": shot_block, "SCREENSHOT": _data_uri(shot),
        "SHOT_COL": "470px" if shot else "0px",
        "SHORT_LINK": html.escape((short or "").replace("https://", "").replace("http://", "")),
        "LINK_DISPLAY": "" if short else "display:none",
        "HINT": HINT.get(lang, HINT["en"]).get(fmt, ""),
    }
    out = TPL_WIDE if wide else TPL
    for k, v in vals.items():
        out = out.replace("{{" + k + "}}", str(v))
    return out


def render_cards(repo: dict, short: str, shot: Path | None, out_dir: Path, lang: str = "de") -> list[dict]:
    from playwright.sync_api import sync_playwright
    out_dir.mkdir(parents=True, exist_ok=True)
    items = []
    with sync_playwright() as p:
        browser = p.chromium.launch()
        for fmt, spec in FORMATS.items():
            page = browser.new_page(viewport={"width": spec["w"], "height": spec["h"]})
            page.set_content(build_html(repo, short, shot, fmt, lang), wait_until="networkidle")
            f = out_dir / f"card-{fmt}-{uuid.uuid4().hex[:6]}.jpg"
            page.screenshot(path=str(f), type="jpeg", quality=92)
            page.close()
            items.append({"file": f.name, "kind": "image", "origin": "card", "format": fmt,
                          "label": f"Grafik · {spec['label']}", "w": spec["w"], "h": spec["h"],
                          "readability": {"level": "good", "label": "für Social Media gestaltet", "eff": None}})
        browser.close()
    return items
