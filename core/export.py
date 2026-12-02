"""Download-Pakete: alle ausgewählten Medien + Texte als ZIP (allgemein oder passend für eine Plattform)."""
from __future__ import annotations

import io
import re
import zipfile
from pathlib import Path

from . import media as mediamod


def slug(s: str) -> str:
    s = re.sub(r"[^\w\-.äöüÄÖÜß ]+", "", s or "").strip().replace(" ", "-")
    return s[:60] or "datei"


def nice_name(i: int, item: dict) -> str:
    ext = Path(item["file"]).suffix.lower()
    return f"{i:02d}-{slug(item.get('label') or item['file'])}{ext}"


HINTS = {
    "de": """repo2social – Export
====================

Ordner "medien": deine Bilder und Videos in der gewählten Reihenfolge.
Ordner "texte":  die Beitragstexte je Plattform (zum Kopieren).

Tipps zum Hochladen von Hand
- Twitch-Story: nur in der Twitch-App (Handy) bzw. über "Story erstellen". Videos höchstens 60 Sekunden, Hochformat 9:16.
- Instagram-Story/Reel: in der Instagram-App hochladen. Link als Link-Sticker hinzufügen.
- TikTok: in der App oder auf tiktok.com/upload hochladen. Musik am besten direkt in TikTok wählen.
- YouTube Shorts: Hochformat-Video in YouTube Studio oder der App hochladen.
- Xing / LinkedIn / Facebook: Beitrag erstellen, Text einfügen, Bilder anhängen.

Bitte nur Musik, Bilder und Videos verwenden, an denen du die Rechte hast.
""",
}


def build_zip(project: dict, pdir: Path, items: list[dict], texts: dict, platform: dict | None = None) -> bytes:
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
        for n, it in enumerate(items, 1):
            f = pdir / it["file"]
            if not f.exists():
                continue
            arc = f"medien/{nice_name(n, it)}"
            if platform and platform.get("convert") and it["kind"] == "image":
                f = mediamod.as_jpeg(f, pdir / "export", platform.get("max_dim", 2048))
                arc = arc.rsplit(".", 1)[0] + ".jpg"
            z.write(f, arc)
            if it.get("alt"):
                z.writestr(arc.rsplit(".", 1)[0] + ".alt.txt", it["alt"])
        for pid, t in (texts or {}).items():
            if t and (not platform or pid == platform["id"]):
                z.writestr(f"texte/{pid}.txt", t)
        z.writestr("LIESMICH.txt", HINTS["de"] + (f"\nZiel: {platform['name']}\n{platform.get('howto', '')}\n" if platform else ""))
    return buf.getvalue()
