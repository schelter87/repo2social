"""Eigene Webseiten ohne GitHub: ZIP, einzelne HTML-Dateien oder ganze Ordner hochladen.
Die Dateien bleiben lokal (data/_sites/…) und werden nur zum Fotografieren lokal ausgeliefert."""
from __future__ import annotations

import json
import re
import shutil
import uuid
import zipfile
from pathlib import Path, PurePosixPath

from . import lang as langmod
from .config import DATA_DIR

SITES = DATA_DIR / "_sites"
MAX_TOTAL = 300 * 1024 * 1024
MAX_FILES = 20000


def _safe_rel(name: str) -> str | None:
    p = PurePosixPath(name.replace("\\", "/"))
    parts = [x for x in p.parts if x not in ("", ".", "/")]
    if not parts or any(x == ".." for x in parts) or re.match(r"^[A-Za-z]:", parts[0]):
        return None
    return "/".join(parts)


def new_site() -> tuple[str, Path]:
    sid = uuid.uuid4().hex[:12]
    d = SITES / sid / "files"
    d.mkdir(parents=True)
    return sid, d


def add_file(root: Path, rel: str, data_iter) -> int:
    rel = _safe_rel(rel)
    if not rel:
        return 0
    dest = (root / rel).resolve()
    if not str(dest).startswith(str(root.resolve())):
        return 0
    dest.parent.mkdir(parents=True, exist_ok=True)
    n = 0
    with open(dest, "wb") as fh:
        for chunk in data_iter:
            fh.write(chunk)
            n += len(chunk)
    if dest.suffix.lower() == ".zip":
        extract_zip(dest, dest.parent)
        dest.unlink(missing_ok=True)
    return n


def extract_zip(zf: Path, dest: Path) -> None:
    with zipfile.ZipFile(zf) as z:
        infos = z.infolist()
        if len(infos) > MAX_FILES or sum(i.file_size for i in infos) > MAX_TOTAL:
            raise ValueError("ZIP ist zu groß (max. 300 MB / 20 000 Dateien).")
        for i in infos:
            if i.is_dir():
                continue
            rel = _safe_rel(i.filename)
            if not rel or rel.startswith("__MACOSX/"):
                continue
            target = (dest / rel).resolve()
            if not str(target).startswith(str(dest.resolve())):
                continue
            target.parent.mkdir(parents=True, exist_ok=True)
            with z.open(i) as src, open(target, "wb") as out:
                shutil.copyfileobj(src, out)


def site_root(sid: str) -> Path:
    if not re.match(r"^[a-f0-9]{12}$", sid):
        raise ValueError("ungültige Seiten-ID")
    root = SITES / sid / "files"
    # Ein einzelner Hüllordner (typisch bei ZIPs) wird übersprungen, damit /css/… funktioniert
    kids = [k for k in root.iterdir() if not k.name.startswith(".")]
    if len(kids) == 1 and kids[0].is_dir():
        return kids[0]
    return root


def describe(sid: str) -> dict:
    root = site_root(sid)
    htmls = sorted((p for p in root.rglob("*") if p.suffix.lower() in (".html", ".htm")),
                   key=lambda p: (p.name.lower() != "index.html", len(p.relative_to(root).parts), str(p)))
    files = []
    for p in htmls[:200]:
        try:
            det = langmod.detect_html(p.read_text(encoding="utf-8", errors="ignore"))
        except Exception:
            det = {}
        files.append({"path": p.relative_to(root).as_posix(), "lang": det.get("lang"),
                      "lang_label": det.get("label"), "title": det.get("title")})
    info = {"site_id": sid, "files": files, "count": sum(1 for _ in root.rglob("*") if _.is_file())}
    (SITES / sid / "site.json").write_text(json.dumps(info), encoding="utf-8")
    return info
