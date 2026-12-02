from __future__ import annotations

import time
from dataclasses import dataclass, field
from pathlib import Path

import requests


@dataclass
class Media:
    path: Path
    kind: str                 # "image" | "video"
    alt: str = ""
    w: int | None = None
    h: int | None = None
    format: str | None = None  # bei generierten Grafiken: feed | story | wide


@dataclass
class Result:
    ok: bool
    url: str | None = None
    message: str = ""
    extra: dict = field(default_factory=dict)


class Platform:
    id = ""
    name = ""
    openness = ""              # Kurzinfo: offen/dezentral/proprietär
    text_limit = 500
    max_images = 4
    max_videos = 1
    mix = False                # Bilder und Videos im selben Beitrag?
    needs_media = False
    needs_public_url = False
    keys: list[str] = []
    note = ""

    def configured(self) -> bool:
        from core import config
        return all(config.get(k) for k in self.keys)

    def describe(self) -> dict:
        return {"id": self.id, "name": self.name, "openness": self.openness, "text_limit": self.text_limit,
                "max_images": self.max_images, "max_videos": self.max_videos, "mix": self.mix,
                "needs_media": self.needs_media, "needs_public_url": self.needs_public_url,
                "configured": self.configured(), "note": self.note}

    def select(self, media: list[Media]) -> tuple[list[Media], list[str]]:
        """Wählt aus der Medienliste aus, was diese Plattform in einem Beitrag erlaubt."""
        warn = []
        feed = [m for m in media if m.format != "story"] or media
        imgs = [m for m in feed if m.kind == "image"]
        vids = [m for m in feed if m.kind == "video"]
        if self.mix:
            chosen = feed[: max(self.max_images, self.max_videos)]
        elif vids and (not imgs or feed[0].kind == "video"):
            chosen = vids[: self.max_videos]
            if imgs:
                warn.append(f"{self.name}: Bilder und Video gehen nicht zusammen – nur das Video wird gepostet.")
        else:
            chosen = imgs[: self.max_images]
            if vids:
                warn.append(f"{self.name}: Videos weggelassen (nicht mit Bildern kombinierbar).")
        if len(feed) > len(chosen) and not warn:
            warn.append(f"{self.name}: nur die ersten {len(chosen)} Medien werden verwendet.")
        if self.max_videos == 0 and vids:
            warn.append(f"{self.name}: Videos werden nicht unterstützt.")
        return chosen, warn

    def publish(self, text: str, media: list[Media], workdir: Path, options: dict) -> Result:
        raise NotImplementedError


def check(r: requests.Response, what: str) -> dict:
    if not r.ok:
        raise RuntimeError(f"{what}: HTTP {r.status_code} – {r.text[:400]}")
    try:
        return r.json()
    except Exception:
        return {}


def poll(fn, ok, fail=lambda v: False, tries: int = 60, delay: float = 3.0, what: str = "Verarbeitung"):
    for _ in range(tries):
        v = fn()
        if ok(v):
            return v
        if fail(v):
            raise RuntimeError(f"{what} fehlgeschlagen: {v}")
        time.sleep(delay)
    raise RuntimeError(f"{what} dauert zu lange")
