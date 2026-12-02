"""Eigene Bilder/Videos annehmen und für jede Plattform passend umwandeln
(Pillow für Bilder, FFmpeg für Videos – beides Open Source)."""
from __future__ import annotations

import io
import json
import shutil
import subprocess
import uuid
from pathlib import Path

from PIL import Image, ImageOps

IMAGE_EXT = {".jpg", ".jpeg", ".png", ".webp", ".gif", ".heic", ".avif", ".bmp"}
VIDEO_EXT = {".mp4", ".mov", ".m4v", ".webm", ".mkv", ".avi"}
HAS_FFMPEG = bool(shutil.which("ffmpeg") and shutil.which("ffprobe"))


def kind_of(filename: str, content_type: str | None) -> str | None:
    ext = Path(filename).suffix.lower()
    if ext in IMAGE_EXT or (content_type or "").startswith("image/"):
        return "image"
    if ext in VIDEO_EXT or (content_type or "").startswith("video/"):
        return "video"
    return None


def probe_video(path: Path) -> dict:
    if not HAS_FFMPEG:
        return {}
    try:
        out = subprocess.run(["ffprobe", "-v", "error", "-print_format", "json", "-show_streams", "-show_format", str(path)],
                             capture_output=True, text=True, timeout=60).stdout
        d = json.loads(out)
        v = next((s for s in d.get("streams", []) if s.get("codec_type") == "video"), {})
        a = next((s for s in d.get("streams", []) if s.get("codec_type") == "audio"), None)
        w, h = int(v.get("width", 0)), int(v.get("height", 0))
        rot = int((v.get("tags") or {}).get("rotate", 0) or 0)
        for sd in v.get("side_data_list", []) or []:
            if "rotation" in sd:
                rot = int(sd["rotation"])
        if abs(rot) in (90, 270):
            w, h = h, w
        return {"w": w, "h": h, "duration": float(d.get("format", {}).get("duration", 0) or 0),
                "vcodec": v.get("codec_name"), "acodec": a.get("codec_name") if a else None,
                "size": path.stat().st_size}
    except Exception:
        return {}


def make_thumb(src: Path, kind: str, out: Path) -> bool:
    try:
        if kind == "video":
            if not HAS_FFMPEG:
                return False
            subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", "0.5", "-i", str(src), "-frames:v", "1",
                            "-vf", "scale=480:-2", str(out)], timeout=60, check=True)
        else:
            im = ImageOps.exif_transpose(Image.open(src))
            im.thumbnail((480, 480))
            im.convert("RGB").save(out, "JPEG", quality=80)
        return out.exists()
    except Exception:
        return False


def register_upload(path: Path, kind: str, thumbs_dir: Path) -> dict:
    item = {"file": path.name, "kind": kind, "origin": "upload", "label": path.name}
    if kind == "image":
        try:
            im = ImageOps.exif_transpose(Image.open(path))
            item["w"], item["h"] = im.size
        except Exception:
            raise ValueError("Bild konnte nicht gelesen werden")
    else:
        info = probe_video(path)
        item.update(w=info.get("w"), h=info.get("h"), duration=info.get("duration"), size=info.get("size"))
    t = thumbs_dir / f"thumb-{uuid.uuid4().hex[:8]}.jpg"
    if make_thumb(path, kind, t):
        item["thumb"] = t.name
    return item


def as_jpeg(src: Path, out_dir: Path, max_dim: int = 2048, max_bytes: int | None = None,
            aspect: tuple[float, float] | None = None) -> Path:
    """JPEG-Variante erzeugen; optional Seitenverhältnis begrenzen (Instagram: 4:5 bis 1.91:1)
    und Dateigröße unter max_bytes drücken (Bluesky: 1 MB)."""
    im = ImageOps.exif_transpose(Image.open(src)).convert("RGB")
    if aspect:
        lo, hi = aspect
        w, h = im.size
        r = w / h
        if r < lo:      # zu hoch → oben/unten auffüllen statt abschneiden
            nw = w; nh = round(w / lo)
            im = _pad(im, nw, nh)
        elif r > hi:    # zu breit
            nh = round(w / hi)
            im = _pad(im, w, nh)
    im.thumbnail((max_dim, max_dim), Image.LANCZOS)
    out = out_dir / f"{src.stem}-{max_dim}-{max_bytes or 0}{'-a' if aspect else ''}.jpg"
    if out.exists():
        return out
    q = 92
    while True:
        buf = io.BytesIO()
        im.save(buf, "JPEG", quality=q, optimize=True, progressive=True)
        if not max_bytes or buf.tell() <= max_bytes or q <= 45:
            if max_bytes and buf.tell() > max_bytes:   # immer noch zu groß → verkleinern
                im.thumbnail((int(im.width * 0.8), int(im.height * 0.8)), Image.LANCZOS)
                q = 85
                continue
            break
        q -= 7
    out.write_bytes(buf.getvalue())
    return out


def _pad(im: Image.Image, w: int, h: int) -> Image.Image:
    bg = Image.new("RGB", (w, h), (13, 17, 23))
    bg.paste(im, ((w - im.width) // 2, (h - im.height) // 2))
    return bg


def as_mp4(src: Path, out_dir: Path, max_seconds: float | None = None) -> Path:
    """Video in H.264/AAC-MP4 umwandeln, falls nötig (das verstehen alle Plattformen)."""
    info = probe_video(src)
    ok = src.suffix.lower() == ".mp4" and info.get("vcodec") == "h264" and info.get("acodec") in (None, "aac")
    too_long = max_seconds and info.get("duration", 0) > max_seconds
    if ok and not too_long:
        return src
    if not HAS_FFMPEG:
        raise RuntimeError("FFmpeg fehlt – Video kann nicht umgewandelt werden (siehe README).")
    out = out_dir / f"{src.stem}-h264{'-cut' if too_long else ''}.mp4"
    if out.exists():
        return out
    cmd = ["ffmpeg", "-y", "-v", "error", "-i", str(src)]
    if too_long:
        cmd += ["-t", str(max_seconds)]
    cmd += ["-c:v", "libx264", "-preset", "veryfast", "-crf", "22", "-pix_fmt", "yuv420p",
            "-vf", "scale='min(1920,iw)':-2", "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart", str(out)]
    subprocess.run(cmd, check=True, timeout=1800)
    return out
