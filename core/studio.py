"""Studio: Text auf Bilder legen und Kurzvideos (Reels, TikTok, Shorts, Twitch-Story) bauen.

Textebenen werden als durchsichtiges PNG mit Chromium gerendert. So funktionieren alle Schriften,
Emojis und Umlaute. Bilder werden mit Pillow zusammengesetzt, Videos mit FFmpeg.
"""
from __future__ import annotations

import html
import json
import shutil
import subprocess
import tempfile
import uuid
from pathlib import Path

from PIL import Image, ImageFilter, ImageEnhance, ImageOps

from .config import ROOT
from . import media as mediamod

FORMATS = {
    "9:16": (1080, 1920, "Hochformat 9:16 – Reels, TikTok, Shorts, Twitch-/Insta-Story"),
    "4:5": (1080, 1350, "Beitrag 4:5 – Instagram, Facebook, LinkedIn"),
    "1:1": (1080, 1080, "Quadrat 1:1"),
    "16:9": (1920, 1080, "Querformat 16:9 – YouTube, X, Mastodon"),
}
# Hinweise zu Längen (nur dort, wo die Grenze gesichert bekannt ist)
TARGETS = {
    "twitch": {"label": "Twitch-Story", "max": 60, "format": "9:16"},
    "igstory": {"label": "Instagram-Story", "max": 60, "format": "9:16"},
    "reels": {"label": "Instagram-Reel", "max": None, "format": "9:16"},
    "tiktok": {"label": "TikTok", "max": None, "format": "9:16"},
    "shorts": {"label": "YouTube Shorts", "max": None, "format": "9:16"},
}
FONTS = {
    "system": "system-ui, -apple-system, 'Segoe UI', Roboto, 'Noto Color Emoji', sans-serif",
    "atkinson": "'Atkinson Hyperlegible', sans-serif",
    "lexend": "Lexend, sans-serif",
    "opendyslexic": "OpenDyslexic, sans-serif",
    "serif": "Georgia, 'Times New Roman', serif",
    "impact": "Impact, 'Arial Black', sans-serif",
}
FONT_DIR = (ROOT / "static" / "fonts").as_uri()
SAFE = {"9:16": (230, 330), "4:5": (70, 70), "1:1": (70, 70), "16:9": (60, 60)}   # oben/unten frei (Plattform-Bedienelemente)


def _overlay_html(w: int, h: int, fmt: str, layers: list[dict], style: dict, full_bg: str | None = None) -> str:
    st = style or {}
    font = FONTS.get(st.get("font", "system"), FONTS["system"])
    scale = w / 1080
    top, bottom = SAFE.get(fmt, (70, 70))
    blocks = []
    for L in layers:
        txt = (L.get("text") or "").strip()
        if not txt:
            continue
        pos = L.get("pos", "bottom")
        size = float(L.get("size") or st.get("size") or 64) * scale
        just = {"top": "flex-start", "middle": "center", "bottom": "flex-end"}[pos if pos in ("top", "middle", "bottom") else "bottom"]
        color = L.get("color") or st.get("color") or "#ffffff"
        box = L.get("box") or st.get("box") or "#000000"
        op = float(L.get("box_opacity", st.get("box_opacity", 0.55)))
        align = L.get("align") or st.get("align") or "center"
        weight = 800 if (L.get("bold", st.get("bold", True))) else 400
        shadow = "0 2px 10px rgba(0,0,0,.6)" if op < 0.2 else "none"
        lines = "<br>".join(html.escape(x) for x in txt.splitlines())
        blocks.append(f'''<div class="lay" style="justify-content:{just}"><div class="t" style="font-size:{size:.0f}px;color:{color};
          background:{_rgba(box, op)};text-align:{align};font-weight:{weight};text-shadow:{shadow}">{lines}</div></div>''')
    bg = f"background:{full_bg};" if full_bg else "background:transparent;"
    return f"""<!DOCTYPE html><html><head><meta charset="utf-8"><style>
@font-face{{font-family:"Atkinson Hyperlegible";src:url({FONT_DIR}/atkinson-hyperlegible-latin-700-normal.woff2);font-weight:700 900}}
@font-face{{font-family:"Atkinson Hyperlegible";src:url({FONT_DIR}/atkinson-hyperlegible-latin-400-normal.woff2);font-weight:400}}
@font-face{{font-family:Lexend;src:url({FONT_DIR}/lexend-latin-700-normal.woff2);font-weight:700 900}}
@font-face{{font-family:Lexend;src:url({FONT_DIR}/lexend-latin-400-normal.woff2);font-weight:400}}
@font-face{{font-family:OpenDyslexic;src:url({FONT_DIR}/opendyslexic-latin-700-normal.woff2);font-weight:700 900}}
@font-face{{font-family:OpenDyslexic;src:url({FONT_DIR}/opendyslexic-latin-400-normal.woff2);font-weight:400}}
html,body{{margin:0;width:{w}px;height:{h}px;{bg}overflow:hidden}}
.lay{{position:absolute;inset:{top*scale:.0f}px {64*scale:.0f}px {bottom*scale:.0f}px;display:flex;flex-direction:column;align-items:stretch}}
.t{{font-family:{font};line-height:1.2;padding:.35em .55em;border-radius:{18*scale:.0f}px;overflow-wrap:anywhere;
   box-decoration-break:clone;-webkit-box-decoration-break:clone}}
</style></head><body>{''.join(blocks)}</body></html>"""


def _rgba(hexc: str, op: float) -> str:
    hexc = hexc.lstrip("#")
    if len(hexc) == 3:
        hexc = "".join(c * 2 for c in hexc)
    try:
        r, g, b = int(hexc[0:2], 16), int(hexc[2:4], 16), int(hexc[4:6], 16)
    except ValueError:
        r, g, b = 0, 0, 0
    return f"rgba({r},{g},{b},{max(0, min(1, op))})"


def render_pngs(jobs: list[tuple[str, int, int, Path]]) -> None:
    """jobs: (html, w, h, out.png) – alles in einer Browser-Sitzung."""
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b = p.chromium.launch()
        for html_s, w, h, out in jobs:
            with tempfile.NamedTemporaryFile("w", suffix=".html", delete=False, encoding="utf-8") as tf:
                tf.write(html_s)
            pg = b.new_page(viewport={"width": w, "height": h})
            pg.goto(Path(tf.name).as_uri(), wait_until="load")
            pg.evaluate("document.fonts.ready")
            pg.screenshot(path=str(out), omit_background=True)
            pg.close()
            Path(tf.name).unlink(missing_ok=True)
        b.close()


def fit_image(src: Path, w: int, h: int, mode: str = "blur") -> Image.Image:
    """Bild ins Zielformat bringen: 'blur' = unscharfer Hintergrund + ganzes Bild, 'cover' = zuschneiden."""
    im = ImageOps.exif_transpose(Image.open(src)).convert("RGB")
    if mode == "cover":
        return ImageOps.fit(im, (w, h), Image.LANCZOS, centering=(0.5, 0.3))
    bg = ImageOps.fit(im, (w, h), Image.LANCZOS).filter(ImageFilter.GaussianBlur(40))
    bg = ImageEnhance.Brightness(bg).enhance(0.6)
    fg = ImageOps.contain(im, (w, h), Image.LANCZOS)
    bg.paste(fg, ((w - fg.width) // 2, (h - fg.height) // 2))
    return bg


def text_images(items: list[dict], fmt: str, style: dict, out_dir: Path, fit: str = "blur") -> list[dict]:
    """items: [{path, layers:[...], label}] → JPEGs mit Text. fmt='original' behält die Bildgröße."""
    out, jobs, todo = [], [], []
    for it in items:
        src = Path(it["path"])
        if fmt == "original":
            im = ImageOps.exif_transpose(Image.open(src)).convert("RGB")
            w, h = im.size
            k = 1080 / max(w, 1)   # Texte relativ zu 1080 px Breite
            base = im
        else:
            w, h, _ = FORMATS[fmt]
            base = fit_image(src, w, h, fit)
        ov = out_dir / f"ov-{uuid.uuid4().hex[:8]}.png"
        jobs.append((_overlay_html(w, h, fmt if fmt != "original" else "1:1", it.get("layers") or [], style), w, h, ov))
        todo.append((base, ov, it))
    render_pngs(jobs)
    for base, ov, it in todo:
        o = Image.open(ov).convert("RGBA")
        comp = Image.alpha_composite(base.convert("RGBA"), o).convert("RGB")
        f = out_dir / f"studio-bild-{uuid.uuid4().hex[:8]}.jpg"
        comp.save(f, "JPEG", quality=92)
        ov.unlink(missing_ok=True)
        out.append({"file": f.name, "kind": "image", "origin": "studio", "label": f"Bild mit Text · {it.get('label', '')}".strip(" ·"),
                    "w": comp.width, "h": comp.height, "format": None,
                    "readability": {"level": "good", "label": "im Studio erstellt", "eff": None}})
    return out


def _run(cmd: list[str]) -> None:
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=3600)
    if r.returncode != 0:
        raise RuntimeError("FFmpeg-Fehler: " + (r.stderr.strip().splitlines() or ["?"])[-1])


def render_video(slides: list[dict], fmt: str, style: dict, out_dir: Path, *, music: Path | None = None,
                 music_volume: float = 0.35, keep_audio: bool = True, zoom: bool = True, fit: str = "blur",
                 outro: dict | None = None, progress=lambda m: None) -> dict:
    """slides: [{path, kind, duration, layers, label}] → MP4 (H.264/AAC, 30 fps)."""
    if not mediamod.HAS_FFMPEG:
        raise RuntimeError("FFmpeg ist nicht installiert – ohne FFmpeg können keine Videos erzeugt werden.")
    w, h, _ = FORMATS[fmt]
    tmp = Path(tempfile.mkdtemp(prefix="studio-", dir=out_dir))
    try:
        slides = list(slides)
        if outro and (outro.get("title") or outro.get("text")):
            slides.append({"kind": "outro", "duration": float(outro.get("duration", 3)), "outro": outro, "layers": []})
        # 1) Text-Ebenen + Abschlussbild als PNG
        jobs = []
        for i, s in enumerate(slides):
            s["_ov"] = tmp / f"ov{i}.png"
            if s["kind"] == "outro":
                o = s["outro"]
                layers = [{"text": o.get("title", ""), "pos": "middle", "size": 96, "box_opacity": 0},
                          {"text": o.get("text", ""), "pos": "bottom", "size": 60, "box": style.get("box", "#ffffff"),
                           "color": style.get("color_outro", "#0d1117"), "box_opacity": 0.95}]
                jobs.append((_overlay_html(w, h, fmt, layers, style, full_bg=o.get("bg") or
                             "radial-gradient(900px 700px at 80% 10%, #6e40c955, transparent 60%), radial-gradient(800px 600px at 10% 90%, #2f81f755, transparent 60%), #0d1117"),
                             w, h, s["_ov"]))
            else:
                jobs.append((_overlay_html(w, h, fmt, s.get("layers") or [], style), w, h, s["_ov"]))
        progress("Texte werden gesetzt …")
        render_pngs(jobs)

        # 2) Jede Folie als eigenes Segment
        segs = []
        common_v = ["-c:v", "libx264", "-preset", "veryfast", "-crf", "21", "-pix_fmt", "yuv420p", "-r", "30"]
        common_a = ["-c:a", "aac", "-b:a", "160k", "-ar", "44100", "-ac", "2"]
        for i, s in enumerate(slides):
            progress(f"Folie {i + 1} von {len(slides)} …")
            seg = tmp / f"seg{i:03d}.mp4"
            d = max(0.5, float(s.get("duration") or 3))
            fade = f"fade=t=in:st=0:d=0.25,fade=t=out:st={max(d - 0.3, 0):.2f}:d=0.3"
            if s["kind"] in ("image", "outro"):
                frame = tmp / f"frame{i}.png"
                if s["kind"] == "outro":
                    shutil.copy(s["_ov"], frame)
                else:
                    base = fit_image(Path(s["path"]), w, h, fit).convert("RGBA")
                    base.save(frame)
                frames = int(d * 30)
                if zoom and s["kind"] == "image":
                    vf = (f"scale={w * 2}:{h * 2},zoompan=z='min(1+0.06*on/{frames},1.06)':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)'"
                          f":d={frames}:s={w}x{h}:fps=30,setsar=1")
                else:
                    vf = f"fps=30,setsar=1"
                inputs = (["-i", str(frame)] if (zoom and s["kind"] == "image")
                          else ["-loop", "1", "-framerate", "30", "-t", f"{d}", "-i", str(frame)])
                if s["kind"] == "image":
                    inputs += ["-loop", "1", "-framerate", "30", "-t", f"{d}", "-i", str(s["_ov"])]
                    fc = f"[0:v]{vf}[b];[b][1:v]overlay=0:0:format=auto,{fade},format=yuv420p[v]"
                else:
                    fc = f"[0:v]{vf},{fade},format=yuv420p[v]"
                _run(["ffmpeg", "-y", "-v", "error", *inputs, "-f", "lavfi", "-t", f"{d}", "-i", "anullsrc=r=44100:cl=stereo",
                      "-filter_complex", fc, "-map", "[v]", "-map", f"{2 if s['kind'] == 'image' else 1}:a",
                      "-t", f"{d}", *common_v, *common_a, str(seg)])
            else:   # Video
                info = mediamod.probe_video(Path(s["path"]))
                dur = info.get("duration") or d
                d = min(dur, float(s.get("duration") or dur))
                fade = f"fade=t=in:st=0:d=0.2,fade=t=out:st={max(d - 0.3, 0):.2f}:d=0.3"
                if fit == "cover":
                    vchain = f"[0:v]scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h},setsar=1[base]"
                else:
                    vchain = (f"[0:v]split[a][b];[a]scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h},boxblur=30:3,"
                              f"eq=brightness=-0.12[bg];[b]scale={w}:{h}:force_original_aspect_ratio=decrease[fg];"
                              f"[bg][fg]overlay=(W-w)/2:(H-h)/2,setsar=1[base]")
                fc = f"{vchain};[base][1:v]overlay=0:0,fps=30,{fade},format=yuv420p[v]"
                has_a = bool(info.get("acodec")) and keep_audio
                inputs = ["-i", str(s["path"]), "-loop", "1", "-t", f"{d}", "-i", str(s["_ov"])]
                if has_a:
                    fc += f";[0:a]aresample=44100,aformat=channel_layouts=stereo,afade=t=out:st={max(d - 0.3, 0):.2f}:d=0.3[a]"
                    amap = "[a]"
                else:
                    inputs += ["-f", "lavfi", "-t", f"{d}", "-i", "anullsrc=r=44100:cl=stereo"]
                    amap = "2:a"
                _run(["ffmpeg", "-y", "-v", "error", *inputs, "-filter_complex", fc, "-map", "[v]", "-map", amap,
                      "-t", f"{d}", *common_v, *common_a, str(seg)])
            segs.append(seg)

        # 3) Zusammenfügen
        progress("Füge zusammen …")
        lst = tmp / "list.txt"
        lst.write_text("".join(f"file '{p.name}'\n" for p in segs))
        joined = tmp / "joined.mp4"
        _run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(lst), "-c", "copy", "-movflags", "+faststart", str(joined)])
        total = mediamod.probe_video(joined).get("duration") or sum(float(s.get("duration") or 3) for s in slides)

        final = out_dir / f"studio-video-{fmt.replace(':', 'x')}-{uuid.uuid4().hex[:6]}.mp4"
        if music:
            progress("Mische Musik …")
            fade_st = max(total - 1.5, 0)
            _run(["ffmpeg", "-y", "-v", "error", "-i", str(joined), "-stream_loop", "-1", "-i", str(music),
                  "-filter_complex", f"[1:a]volume={music_volume:.2f},afade=t=out:st={fade_st:.2f}:d=1.5[m];"
                                     f"[0:a][m]amix=inputs=2:duration=first:normalize=0[a]",
                  "-map", "0:v", "-map", "[a]", "-c:v", "copy", *common_a, "-t", f"{total:.2f}", "-movflags", "+faststart", str(final)])
        else:
            shutil.move(joined, final)
        thumb = out_dir / f"thumb-{uuid.uuid4().hex[:8]}.jpg"
        mediamod.make_thumb(final, "video", thumb)
        warn = [f"{t['label']}: höchstens {t['max']} s – dein Video ist {total:.0f} s lang"
                for t in TARGETS.values() if t["max"] and total > t["max"] and fmt == t["format"]]
        return {"file": final.name, "kind": "video", "origin": "studio", "label": f"Kurzvideo {fmt} · {total:.0f} s",
                "w": w, "h": h, "duration": total, "thumb": thumb.name if thumb.exists() else None,
                "format": None, "warnings": warn,
                "readability": {"level": "good", "label": "im Studio erstellt", "eff": None}}
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
