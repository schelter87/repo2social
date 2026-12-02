"""Screenshots in mehreren Bildschirmgrößen und Sprachen – mit Lesbarkeitsprüfung.

Lesbarkeit: Wir messen im Browser die echte Schriftgröße jedes sichtbaren Textes und
rechnen aus, wie groß sie auf einem Handy erscheint, wenn das Bild dort in voller Breite
(≈ 390 CSS-Pixel) gezeigt wird. Dazu kommt eine einfache Kontrastprüfung (WCAG-Formel).
Bei großen Bildschirmen (Desktop/Tablet) wird zusätzlich ein vergrößerter Ausschnitt um
die Hauptüberschrift erzeugt, damit die Schrift auf dem Handy lesbar bleibt.
"""
from __future__ import annotations

import functools
import hashlib
import http.server
import threading
import uuid
from pathlib import Path

from . import lang as langmod

PHONE_WIDTH = 390          # so breit wird ein Bild auf dem Handy angezeigt (CSS-px)
GOOD_PX, OK_PX = 11.0, 8.5  # ab dieser effektiven Größe gilt Text als gut / noch lesbar

VIEWPORTS = [
    {"id": "desktop", "label": "Desktop", "w": 1440, "h": 900, "mobile": False},
    {"id": "tablet", "label": "Tablet", "w": 820, "h": 1180, "mobile": True},
    {"id": "mobile", "label": "Handy", "w": 390, "h": 844, "mobile": True},
]
LOCALES = {"de": "de-DE", "en": "en-US"}

HIDE_CSS = """
*,*::before,*::after{animation-duration:0s!important;animation-delay:0s!important;transition:none!important;caret-color:transparent!important}
#onetrust-banner-sdk,.cookie,.cookies,.cookie-banner,.cookie-consent,#cookie-banner,#cookieConsent,.cc-window,.cc-banner,
[id*=cookie-notice],[class*=cookie-notice],[aria-label*=cookie i]{display:none!important}
"""

MEASURE_JS = r"""
(clip) => {
  const L = c => { c /= 255; return c <= 0.03928 ? c/12.92 : Math.pow((c+0.055)/1.055, 2.4); };
  const lum = ([r,g,b]) => 0.2126*L(r) + 0.7152*L(g) + 0.0722*L(b);
  const parse = s => { const m = s.match(/rgba?\(([^)]+)\)/); if (!m) return null;
    const p = m[1].split(/[ ,\/]+/).filter(Boolean).map(Number); return {rgb: p.slice(0,3), a: p.length > 3 ? p[3] : 1}; };
  const bgOf = el => { for (let e = el; e; e = e.parentElement) {
      const cs = getComputedStyle(e); if (cs.backgroundImage && cs.backgroundImage !== 'none') return null;
      const c = parse(cs.backgroundColor); if (c && c.a > 0.5) return c.rgb; }
    return [255,255,255]; };
  const sx = window.scrollX, sy = window.scrollY;
  const box = clip || {x: sx, y: sy, width: innerWidth, height: innerHeight};
  const samples = []; let lowContrast = 0, measured = 0, chars = 0;
  const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
  let n;
  while ((n = walker.nextNode())) {
    const t = n.textContent.replace(/\s+/g, ' ').trim(); if (t.length < 2) continue;
    const el = n.parentElement; if (!el) continue;
    const cs = getComputedStyle(el);
    if (cs.visibility === 'hidden' || cs.display === 'none' || parseFloat(cs.opacity) < 0.3) continue;
    const range = document.createRange(); range.selectNodeContents(n);
    const r = range.getBoundingClientRect(); if (r.width < 1 || r.height < 1) continue;
    const ax = r.left + sx, ay = r.top + sy;
    if (ax + r.width < box.x || ax > box.x + box.width || ay + r.height < box.y || ay > box.y + box.height) continue;
    const fs = parseFloat(cs.fontSize); const w = t.length;
    samples.push([fs, w]); chars += w;
    const fg = parse(cs.color), bg = bgOf(el);
    if (fg && bg) { const a = lum(fg.rgb), b = lum(bg); const ratio = (Math.max(a,b)+0.05)/(Math.min(a,b)+0.05);
      measured += w; if (ratio < 3) lowContrast += w; }
  }
  samples.sort((a,b) => a[0]-b[0]);
  const pct = p => { let acc = 0; const lim = chars * p; for (const [fs,w] of samples) { acc += w; if (acc >= lim) return fs; } return samples.length ? samples[samples.length-1][0] : 0; };
  return { chars, p20: pct(0.2), p50: pct(0.5), lowContrastShare: measured ? lowContrast/measured : 0,
           text: document.body.innerText.slice(0, 4000) };
}
"""

HERO_JS = r"""
() => {
  // Textbreite (nicht Blockbreite) von Hauptüberschrift + den nächsten Textelementen messen
  const textRect = el => { const r = document.createRange(); r.selectNodeContents(el); return r.getBoundingClientRect(); };
  const hs = [...document.querySelectorAll('h1, h2')].filter(e => { const r = textRect(e); return r.width > 20 && r.top < innerHeight * 1.5; });
  if (!hs.length) return null;
  const h = hs[0];
  const els = [h];
  let n = h.nextElementSibling;
  while (n && els.length < 3) { if (n.innerText && n.innerText.trim()) els.push(n); n = n.nextElementSibling; }
  let x1 = 1e9, y1 = 1e9, x2 = -1e9, y2 = -1e9;
  for (const e of els) { const r = textRect(e); if (r.width < 1) continue;
    x1 = Math.min(x1, r.left); y1 = Math.min(y1, r.top); x2 = Math.max(x2, r.right); y2 = Math.max(y2, r.bottom); }
  const body = [...document.querySelectorAll('p, li')].map(e => parseFloat(getComputedStyle(e).fontSize)).filter(Boolean).sort((a,b) => a-b);
  return { x: x1 + scrollX, y: y1 + scrollY, w: x2 - x1, h: y2 - y1,
           bodyFs: body.length ? body[Math.floor(body.length/2)] : 16,
           pageW: document.documentElement.scrollWidth, pageH: document.documentElement.scrollHeight };
}
"""


def rate(m: dict, css_width: float) -> dict:
    if m["chars"] < 20:
        return {"level": "visual", "label": "kaum Text", "eff": None}
    f = PHONE_WIDTH / css_width
    eff, eff20 = m["p50"] * f, m["p20"] * f
    if eff >= GOOD_PX and eff20 >= OK_PX:
        level = "good"
    elif eff >= OK_PX:
        level = "ok"
    else:
        level = "bad"
    if m["lowContrastShare"] > 0.3 and level != "bad":
        level = "ok" if level == "good" else "bad"
    labels = {"good": "gut lesbar", "ok": "grenzwertig", "bad": "zu klein"}
    return {"level": level, "label": labels[level], "eff": round(eff, 1), "eff_small": round(eff20, 1),
            "low_contrast": round(m["lowContrastShare"] * 100)}


class _QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


def serve_dir(directory: Path) -> tuple[http.server.ThreadingHTTPServer, str]:
    handler = functools.partial(_QuietHandler, directory=str(directory))
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv, f"http://127.0.0.1:{srv.server_address[1]}/"


def capture(url: str, out_dir: Path, source_label: str, progress=lambda msg: None) -> list[dict]:
    """Erstellt alle Screenshots für eine Seite. Gibt Medien-Einträge zurück."""
    from playwright.sync_api import sync_playwright

    out_dir.mkdir(parents=True, exist_ok=True)
    items: list[dict] = []
    with sync_playwright() as p:
        browser = p.chromium.launch()
        try:
            # 1) Herausfinden, ob die Seite je nach Browsersprache anders aussieht
            texts = {}
            for code, loc in LOCALES.items():
                ctx = browser.new_context(locale=loc, viewport={"width": 390, "height": 844},
                                          extra_http_headers={"Accept-Language": f"{loc},{code};q=0.9"})
                pg = ctx.new_page()
                _load(pg, url)
                texts[code] = pg.evaluate("() => document.body.innerText")
                ctx.close()
            variants = ["de"]
            if hashlib.sha1(texts["de"].encode()).digest() != hashlib.sha1(texts["en"].encode()).digest():
                variants = ["de", "en"]          # Seite übersetzt sich selbst → beide Sprachen fotografieren
            else:
                variants = [langmod.detect(texts["de"]).get("lang") or "de"]
                if variants[0] not in LOCALES:
                    variants = ["en"]

            # 2) Für jede Sprache × Bildschirmgröße fotografieren
            for code in variants:
                loc = LOCALES.get(code, "en-US")
                for vp in VIEWPORTS:
                    progress(f"{source_label}: {vp['label']} ({code.upper()})")
                    ctx = browser.new_context(locale=loc, viewport={"width": vp["w"], "height": vp["h"]},
                                              device_scale_factor=2, is_mobile=vp["mobile"], has_touch=vp["mobile"],
                                              extra_http_headers={"Accept-Language": f"{loc},{code};q=0.9"})
                    pg = ctx.new_page()
                    _load(pg, url)
                    m = pg.evaluate(MEASURE_JS, None)
                    detected = langmod.detect(m["text"])
                    base = {"source": source_label, "url": url, "locale": code, "viewport": vp["id"],
                            "lang": detected.get("lang"), "lang_label": detected.get("label")}

                    # a) ganzer erster Bildschirm
                    f = out_dir / f"{uuid.uuid4().hex[:10]}.png"
                    pg.screenshot(path=str(f))
                    items.append({**base, "file": f.name, "kind": "image", "origin": "screenshot",
                                  "label": f"{vp['label']} · ganzer Bildschirm", "w": vp["w"] * 2, "h": vp["h"] * 2,
                                  "readability": rate(m, vp["w"])})

                    # b) Handy: zusätzlich 4:5-Ausschnitt (passt in Feed-Beiträge ohne Beschnitt)
                    if vp["id"] == "mobile":
                        clip = {"x": 0, "y": 0, "width": vp["w"], "height": round(vp["w"] * 5 / 4)}
                        items.append(_clip_shot(pg, clip, out_dir, base, "Handy · Feed-Format 4:5"))

                    # c) Desktop/Tablet: vergrößerter Ausschnitt um die Hauptüberschrift
                    if vp["id"] != "mobile":
                        hero = pg.evaluate(HERO_JS)
                        if hero:
                            need_w = hero["bodyFs"] * PHONE_WIDTH / GOOD_PX   # so schmal muss der Ausschnitt sein
                            cw = min(vp["w"], max(need_w, hero["w"] + 60, 320))
                            ch = cw * 5 / 4
                            cx = max(0, min(hero["x"] + hero["w"] / 2 - cw / 2, hero["pageW"] - cw))
                            cy = max(0, min(hero["y"] - 60, hero["pageH"] - ch))
                            if cw < vp["w"] * 0.95:
                                clip = {"x": round(cx), "y": round(cy), "width": round(cw), "height": round(ch)}
                                items.append(_clip_shot(pg, clip, out_dir, base, f"{vp['label']} · Ausschnitt (vergrößert)"))
                    ctx.close()
        finally:
            browser.close()
    return items


def _load(pg, url: str) -> None:
    try:
        pg.goto(url, wait_until="networkidle", timeout=40_000)
    except Exception:
        pg.goto(url, wait_until="load", timeout=40_000)
    pg.add_style_tag(content=HIDE_CSS)
    try:
        pg.evaluate("document.fonts && document.fonts.ready")
    except Exception:
        pass
    pg.wait_for_timeout(600)


def _clip_shot(pg, clip: dict, out_dir: Path, base: dict, label: str) -> dict:
    m = pg.evaluate(MEASURE_JS, clip)
    f = out_dir / f"{uuid.uuid4().hex[:10]}.png"
    pg.screenshot(path=str(f), clip=clip, full_page=True)
    return {**base, "file": f.name, "kind": "image", "origin": "screenshot", "label": label,
            "w": clip["width"] * 2, "h": clip["height"] * 2, "readability": rate(m, clip["width"])}
