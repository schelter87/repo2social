// repo2social · Anzeige-Einstellungen & Barrierefreiheit · MIT · (c) 2026 schelter87
// Wird im <head> geladen, damit Farben/Zoom schon vor dem ersten Zeichnen gelten (kein Flackern).
(() => {
"use strict";
const KEY = "r2s-display";
const DEFAULTS = {
  theme: "auto",                 // auto | light | dark
  colors: { bg: null, text: null, accent: null, border: null, focus: null },
  font: "system", customFont: "",
  fontScale: 1, lineHeight: 1.5, letterSpacing: 0, wordSpacing: 0,
  borderWidth: 1, borderStyle: "solid", radius: 12, strongBorders: false,
  focusWidth: 3, zoom: 1, reduceMotion: "auto", underlineLinks: true, bigTargets: false,
};
const ZOOMS = [0.5, 0.67, 0.75, 0.8, 0.9, 1, 1.1, 1.25, 1.5, 1.75, 2, 2.5, 3];
const FONTS = [
  ["system", "Systemschrift", "system-ui, -apple-system, 'Segoe UI', Roboto, sans-serif", true],
  ["atkinson", "Atkinson Hyperlegible – für Sehbehinderung entwickelt", "'Atkinson Hyperlegible', sans-serif", true],
  ["lexend", "Lexend – ruhiges Schriftbild, gut lesbar", "Lexend, sans-serif", true],
  ["opendyslexic", "OpenDyslexic – für Legasthenie", "OpenDyslexic, sans-serif", true],
  ["verdana", "Verdana", "Verdana, Geneva, sans-serif"],
  ["arial", "Arial", "Arial, Helvetica, sans-serif"],
  ["tahoma", "Tahoma", "Tahoma, sans-serif"],
  ["georgia", "Georgia (Serifen)", "Georgia, 'Times New Roman', serif"],
  ["comic", "Comic Sans MS", "'Comic Sans MS', 'Comic Neue', cursive"],
  ["mono", "Festbreite (Monospace)", "ui-monospace, 'Cascadia Mono', Consolas, monospace"],
  ["custom", "Eigene installierte Schrift …", null],
];
const PRESETS = [
  ["Standard", { bg: null, text: null, accent: null, border: null, focus: null }],
  ["Hoher Kontrast dunkel", { bg: "#000000", text: "#ffffff", accent: "#ffd60a", border: "#ffffff", focus: "#00e5ff" }],
  ["Hoher Kontrast hell", { bg: "#ffffff", text: "#000000", accent: "#0000c8", border: "#000000", focus: "#d00000" }],
  ["Gelb auf Schwarz", { bg: "#000000", text: "#ffff00", accent: "#00ffff", border: "#ffff00", focus: "#ff66ff" }],
  ["Weiß auf Blau", { bg: "#002a5c", text: "#ffffff", accent: "#ffd166", border: "#9cc3ff", focus: "#ffd166" }],
  ["Sepia (augenschonend)", { bg: "#f4ecd8", text: "#3b2f1e", accent: "#8a4b08", border: "#bfa77a", focus: "#0057d9" }],
  ["Creme (Legasthenie)", { bg: "#fdf6e3", text: "#1f2a44", accent: "#1f5fbf", border: "#c9bfa5", focus: "#c2185b" }],
  ["Dunkelgrau sanft", { bg: "#1e1e1e", text: "#d4d4d4", accent: "#6cb6ff", border: "#4a4a4a", focus: "#ffb86c" }],
];
const COLOR_LABELS = { bg: "Hintergrundfarbe", text: "Textfarbe", accent: "Akzentfarbe (Knöpfe, Auswahl)", border: "Rahmenfarbe", focus: "Fokusrahmen (Tastatur)" };

// ------------------------------------------------------------ Speichern / Laden
let S = load();
function load() {
  try { const v = JSON.parse(localStorage.getItem(KEY)); return v ? deepMerge(structuredClone(DEFAULTS), v) : structuredClone(DEFAULTS); }
  catch { return structuredClone(DEFAULTS); }
}
function deepMerge(a, b) { for (const k in b) a[k] = b[k] && typeof b[k] === "object" && !Array.isArray(b[k]) ? deepMerge(a[k] || {}, b[k]) : b[k]; return a; }
function save() { try { localStorage.setItem(KEY, JSON.stringify(S)); } catch {} }

// ------------------------------------------------------------ Farb-Mathematik
const clamp = (v, a, b) => Math.min(b, Math.max(a, v));
function hexToRgb(h) { h = h.replace("#", ""); if (h.length === 3) h = [...h].map(c => c + c).join(""); const n = parseInt(h, 16); return [n >> 16 & 255, n >> 8 & 255, n & 255]; }
const rgbToHex = (r, g, b) => "#" + [r, g, b].map(v => clamp(Math.round(v), 0, 255).toString(16).padStart(2, "0")).join("");
function rgbToHsv(r, g, b) { r /= 255; g /= 255; b /= 255; const mx = Math.max(r, g, b), mn = Math.min(r, g, b), d = mx - mn;
  let h = 0; if (d) h = mx === r ? ((g - b) / d) % 6 : mx === g ? (b - r) / d + 2 : (r - g) / d + 4;
  return [(h * 60 + 360) % 360, mx ? d / mx : 0, mx]; }
function hsvToRgb(h, s, v) { const f = n => { const k = (n + h / 60) % 6; return v - v * s * Math.max(0, Math.min(k, 4 - k, 1)); };
  return [f(5) * 255, f(3) * 255, f(1) * 255]; }
function rgbToHsl(r, g, b) { r /= 255; g /= 255; b /= 255; const mx = Math.max(r, g, b), mn = Math.min(r, g, b), l = (mx + mn) / 2, d = mx - mn;
  let h = 0, s = 0; if (d) { s = d / (1 - Math.abs(2 * l - 1)); h = mx === r ? ((g - b) / d) % 6 : mx === g ? (b - r) / d + 2 : (r - g) / d + 4; }
  return [(h * 60 + 360) % 360, s, l]; }
function hslToRgb(h, s, l) { const a = s * Math.min(l, 1 - l), f = n => { const k = (n + h / 30) % 12; return l - a * Math.max(-1, Math.min(k - 3, 9 - k, 1)); };
  return [f(0) * 255, f(8) * 255, f(4) * 255]; }
function lum([r, g, b]) { const L = c => { c /= 255; return c <= 0.03928 ? c / 12.92 : ((c + 0.055) / 1.055) ** 2.4; }; return 0.2126 * L(r) + 0.7152 * L(g) + 0.0722 * L(b); }
function contrast(a, b) { const x = lum(hexToRgb(a)), y = lum(hexToRgb(b)); return (Math.max(x, y) + 0.05) / (Math.min(x, y) + 0.05); }
function mix(a, b, t) { const A = hexToRgb(a), B = hexToRgb(b); return rgbToHex(...A.map((v, i) => v + (B[i] - v) * t)); }
function parseAny(str) {   // akzeptiert #hex, rgb(), hsl(), Farbnamen …
  str = String(str || "").trim(); if (!str) return null;
  if (/^#?[0-9a-f]{3}([0-9a-f]{3})?$/i.test(str)) return "#" + str.replace("#", "").toLowerCase().replace(/^(.)(.)(.)$/, "$1$1$2$2$3$3");
  const c = document.createElement("canvas").getContext("2d"); c.fillStyle = "#010203"; c.fillStyle = str;
  const v = c.fillStyle; if (v === "#010203" && !/010203/.test(str)) return null;
  if (v.startsWith("#")) return v;
  const m = v.match(/\d+(\.\d+)?/g); return m ? rgbToHex(+m[0], +m[1], +m[2]) : null;
}
const readable = (bg) => contrast(bg, "#ffffff") >= contrast(bg, "#000000") ? "#ffffff" : "#000000";

// ------------------------------------------------------------ Anwenden
const root = document.documentElement;
const mq = matchMedia("(prefers-color-scheme: dark)");
const mqMotion = matchMedia("(prefers-reduced-motion: reduce)");
const VARS = ["--bg", "--panel", "--chip", "--text", "--muted", "--line", "--accent", "--accent-2", "--on-accent", "--focus"];

function apply() {
  const theme = S.theme === "auto" ? (mq.matches ? "dark" : "light") : S.theme;
  root.dataset.theme = theme;
  VARS.forEach(v => root.style.removeProperty(v)); root.style.removeProperty("color-scheme");
  const cs = getComputedStyle(root), base = v => parseAny(cs.getPropertyValue(v)) || "#000000";
  const c = S.colors;
  const bg = c.bg || base("--bg"), text = c.text || base("--text");
  if (c.bg || c.text) {
    const dark = lum(hexToRgb(bg)) < 0.2;
    root.style.setProperty("--bg", bg);
    root.style.setProperty("--panel", c.bg ? mix(bg, text, dark ? 0.05 : 0.025) : base("--panel"));
    root.style.setProperty("--chip", mix(bg, text, 0.1));
    root.style.setProperty("--text", text);
    root.style.setProperty("--muted", mix(text, bg, 0.22));
    root.style.setProperty("color-scheme", dark ? "dark" : "light");
    if (!c.border) root.style.setProperty("--line", mix(bg, text, 0.38));
  }
  if (c.border) root.style.setProperty("--line", c.border);
  if (c.accent) {
    root.style.setProperty("--accent", c.accent);
    root.style.setProperty("--accent-2", mix(c.accent, readable(c.accent) === "#ffffff" ? "#000000" : "#ffffff", 0.18));
    root.style.setProperty("--on-accent", readable(c.accent));
  }
  if (c.focus) root.style.setProperty("--focus", c.focus);

  const f = FONTS.find(x => x[0] === S.font);
  root.style.setProperty("--font", S.font === "custom" && S.customFont ? `"${S.customFont.replace(/"/g, "")}", system-ui, sans-serif` : (f?.[2] || FONTS[0][2]));
  root.style.setProperty("--fs", S.fontScale);
  root.style.setProperty("--lh", S.lineHeight);
  root.style.setProperty("--ls", S.letterSpacing + "em");
  root.style.setProperty("--ws", S.wordSpacing + "em");
  root.style.setProperty("--bw", S.borderWidth + "px");
  root.style.setProperty("--bs", S.borderStyle);
  root.style.setProperty("--radius", S.radius + "px");
  root.style.setProperty("--fw", S.focusWidth + "px");
  root.style.zoom = S.zoom;
  root.classList.toggle("strong-borders", S.strongBorders);
  root.classList.toggle("u-links", S.underlineLinks);
  root.classList.toggle("big-targets", S.bigTargets);
  root.classList.toggle("reduce-motion", S.reduceMotion === "on" || (S.reduceMotion === "auto" && mqMotion.matches));
  document.dispatchEvent(new CustomEvent("r2s-display"));
}
mq.addEventListener?.("change", () => { apply(); syncHeader(); });
apply();

function set(path, value) {
  const keys = path.split("."); let o = S; while (keys.length > 1) o = o[keys.shift()]; o[keys[0]] = value;
  save(); apply(); syncHeader();
}

// ------------------------------------------------------------ Farbwähler (2D-Feld + Farbton + Eingabefelder)
function ColorPicker(el, initial, onChange, label) {
  let [h, s, v] = rgbToHsv(...hexToRgb(initial || "#808080"));
  const id = "cp" + Math.random().toString(36).slice(2, 8);
  el.innerHTML = `<div class="cp">
    <div class="cp-sv" tabindex="0" role="slider" aria-label="${label}: Farbfeld. Pfeil links/rechts = Sättigung, Pfeil hoch/runter = Helligkeit, mit Umschalt in größeren Schritten"
         aria-valuemin="0" aria-valuemax="100"><div class="cp-dot"></div></div>
    <div class="cp-side">
      <label for="${id}-h"><b>Farbton</b></label>
      <input id="${id}-h" class="cp-hue" type="range" min="0" max="360" step="1">
      <div class="cp-prev" aria-hidden="true"><span class="p-old">vorher</span><span class="p-new">neu</span></div>
      <div class="cp-fields">
        <label class="wide">HEX oder Farbname <input class="f-hex" spellcheck="false" autocomplete="off"></label>
        <label>R <input class="f-r" type="number" min="0" max="255" inputmode="numeric"></label>
        <label>G <input class="f-g" type="number" min="0" max="255" inputmode="numeric"></label>
        <label>B <input class="f-b" type="number" min="0" max="255" inputmode="numeric"></label>
        <label>H° <input class="f-hh" type="number" min="0" max="360" inputmode="numeric"></label>
        <label>S % <input class="f-ss" type="number" min="0" max="100" inputmode="numeric"></label>
        <label>L % <input class="f-ll" type="number" min="0" max="100" inputmode="numeric"></label>
      </div>
      <div class="cp-sw" role="group" aria-label="Schnellauswahl"></div>
      <div class="cp-acts">${window.EyeDropper ? `<button type="button" class="small f-eye">💧 Pipette</button>` : ""}</div>
    </div></div>`;
  const sv = el.querySelector(".cp-sv"), dot = el.querySelector(".cp-dot"), hue = el.querySelector(".cp-hue");
  const q = c => el.querySelector(c);
  q(".p-old").style.background = initial || "transparent"; q(".p-old").style.color = initial ? readable(initial) : "inherit";
  const sws = ["#000000", "#ffffff", "#1b1f24", "#f6f7f9", "#ffff00", "#ffd60a", "#00e5ff", "#0000c8", "#4b4bc8", "#d00000", "#116329", "#f4ecd8", "#fdf6e3", "#002a5c"];
  q(".cp-sw").innerHTML = sws.map(c => `<button type="button" style="background:${c}" data-c="${c}" aria-label="Farbe ${c}" title="${c}"></button>`).join("");

  const hex = () => rgbToHex(...hsvToRgb(h, s, v));
  function render(skip) {
    const x = hex(), rgb = hexToRgb(x), hsl = rgbToHsl(...rgb);
    sv.style.backgroundColor = `hsl(${h} 100% 50%)`;
    dot.style.left = s * 100 + "%"; dot.style.top = (1 - v) * 100 + "%";
    sv.setAttribute("aria-valuenow", Math.round(v * 100));
    sv.setAttribute("aria-valuetext", `${x}, Sättigung ${Math.round(s * 100)} %, Helligkeit ${Math.round(v * 100)} %`);
    if (skip !== "hue") hue.value = Math.round(h);
    hue.setAttribute("aria-valuetext", `Farbton ${Math.round(h)} Grad`);
    q(".p-new").style.background = x; q(".p-new").style.color = readable(x);
    if (skip !== "hex") q(".f-hex").value = x;
    if (skip !== "rgb") { q(".f-r").value = rgb[0]; q(".f-g").value = rgb[1]; q(".f-b").value = rgb[2]; }
    if (skip !== "hsl") { q(".f-hh").value = Math.round(hsl[0]); q(".f-ss").value = Math.round(hsl[1] * 100); q(".f-ll").value = Math.round(hsl[2] * 100); }
  }
  const emit = skip => { render(skip); onChange(hex()); };
  function setHex(x, skip) { const p = parseAny(x); if (!p) return false; const hv = rgbToHsv(...hexToRgb(p)); if (hv[1] > 0.001) h = hv[0]; s = hv[1]; v = hv[2]; emit(skip); return true; }

  const fromPointer = e => { const r = sv.getBoundingClientRect(); s = clamp((e.clientX - r.left) / r.width, 0, 1); v = 1 - clamp((e.clientY - r.top) / r.height, 0, 1); emit(); };
  sv.addEventListener("pointerdown", e => { sv.setPointerCapture(e.pointerId); sv.focus(); fromPointer(e); });
  sv.addEventListener("pointermove", e => { if (sv.hasPointerCapture(e.pointerId)) fromPointer(e); });
  sv.addEventListener("keydown", e => {
    const st = e.shiftKey ? 0.1 : 0.01, m = { ArrowLeft: [-st, 0], ArrowRight: [st, 0], ArrowUp: [0, st], ArrowDown: [0, -st],
      PageUp: [0, 0.1], PageDown: [0, -0.1], Home: [-1, 0], End: [1, 0] }[e.key];
    if (!m) return; e.preventDefault(); s = clamp(s + m[0], 0, 1); v = clamp(v + m[1], 0, 1); emit();
  });
  hue.addEventListener("input", () => { h = +hue.value; emit("hue"); });
  q(".f-hex").addEventListener("input", e => { const ok = setHex(e.target.value, "hex"); e.target.setAttribute("aria-invalid", ok ? "false" : "true"); });
  q(".f-hex").addEventListener("blur", () => render());
  ["f-r", "f-g", "f-b"].forEach(c => q("." + c).addEventListener("input", () =>
    setHex(rgbToHex(+q(".f-r").value || 0, +q(".f-g").value || 0, +q(".f-b").value || 0), "rgb")));
  ["f-hh", "f-ss", "f-ll"].forEach(c => q("." + c).addEventListener("input", () =>
    setHex(rgbToHex(...hslToRgb(clamp(+q(".f-hh").value || 0, 0, 360), clamp(+q(".f-ss").value || 0, 0, 100) / 100, clamp(+q(".f-ll").value || 0, 0, 100) / 100)), "hsl")));
  q(".cp-sw").addEventListener("click", e => { const c = e.target.dataset?.c; if (c) setHex(c); });
  q(".f-eye")?.addEventListener("click", async () => { try { const r = await new EyeDropper().open(); setHex(r.sRGBHex); } catch {} });
  render();
  return { set: x => setHex(x) };
}

// ------------------------------------------------------------ Oberfläche des Bereichs „Anzeige“
const $ = (s, el = document) => el.querySelector(s);
function rangeRow(id, label, path, min, max, step, fmt) {
  const val = path.split(".").reduce((o, k) => o[k], S);
  return `<div class="rng"><label for="${id}">${label}</label>
    <input id="${id}" type="range" min="${min}" max="${max}" step="${step}" value="${val}" data-path="${path}" data-fmt="${fmt}" aria-valuetext="${fmtVal(val, fmt)}">
    <output for="${id}">${fmtVal(val, fmt)}</output></div>`;
}
function fmtVal(v, f) { v = +v; return f === "%" ? Math.round(v * 100) + " %" : f === "px" ? v + " px" : f === "em" ? v.toFixed(2) + " em" : f === "x" ? v.toFixed(2) + "×" : String(v); }
function fontAvailable(name) {
  if (["system", "custom"].includes(name)) return null;
  const f = FONTS.find(x => x[0] === name); if (f?.[3]) return true;
  const fam = f[2].split(",")[0].replace(/['"]/g, "").trim();
  const c = document.createElement("canvas").getContext("2d"), t = "mmmmmmmmmmlliWW@#ÄÖÜß";
  return ["monospace", "serif"].some(b => { c.font = `40px ${b}`; const w1 = c.measureText(t).width; c.font = `40px "${fam}", ${b}`; return c.measureText(t).width !== w1; });
}

function buildPanel() {
  const body = $("#displayBody");
  const VAR = { bg: "--bg", text: "--text", accent: "--accent", border: "--line", focus: "--focus" };
  const colorRows = Object.keys(COLOR_LABELS).map(k => `
    <details class="colorrow" data-color="${k}">
      <summary><span class="sw" style="background:${S.colors[k] || `var(${VAR[k]})`}"></span><span>${COLOR_LABELS[k]}</span>
        <code>${S.colors[k] || "Standard"}</code></summary>
      <div class="body"><div class="cp-host"></div>
        <div class="row"><button type="button" class="small" data-reset="${k}">Auf Standard zurücksetzen</button></div></div>
    </details>`).join("");

  body.innerHTML = `
  <section class="dsec" aria-labelledby="d-theme"><h3 id="d-theme">Hell / Dunkel</h3>
    <div class="seg" role="radiogroup" aria-labelledby="d-theme">
      ${[["auto", "🖥 Wie das System"], ["light", "☀️ Hell"], ["dark", "🌙 Dunkel"]].map(([v, l]) =>
        `<label class="check"><input type="radio" name="theme" value="${v}" ${S.theme === v ? "checked" : ""}> ${l}</label>`).join("")}
    </div></section>

  <section class="dsec" aria-labelledby="d-pre"><h3 id="d-pre">Farbschemas</h3>
    <p class="hint">Ein Klick setzt alle Farben auf einmal. Danach kannst du jede Farbe einzeln anpassen.</p>
    <div class="presets">${PRESETS.map(([n, c], i) => `<button type="button" data-preset="${i}">
      <span class="sw2" aria-hidden="true" style="background:${c.bg || "var(--bg)"};color:${c.text || "var(--text)"};border-color:${c.accent || "var(--accent)"}">Aa</span>${n}</button>`).join("")}</div>
  </section>

  <section class="dsec" aria-labelledby="d-col"><h3 id="d-col">Eigene Farben</h3>
    <p class="hint">Farbe im Feld mit Maus/Finger oder mit den Pfeiltasten wählen, oder als HEX, RGB, HSL oder Farbname (z. B. <code>navy</code>) eintippen.</p>
    ${colorRows}
    <div class="contrast" id="contrastBox" aria-live="polite"></div>
  </section>

  <section class="dsec" aria-labelledby="d-font"><h3 id="d-font">Schrift</h3>
    <div class="fontpick" role="radiogroup" aria-labelledby="d-font">
      ${FONTS.map(([id, label, fam]) => { const a = fontAvailable(id);
        return `<label><input type="radio" name="font" value="${id}" ${S.font === id ? "checked" : ""}>
          <span class="sample" style="${fam ? `font-family:${fam}` : ""}">${label}</span>
          ${a === true ? `<span class="avail">✓ verfügbar</span>` : a === false ? `<span class="avail">nicht installiert</span>` : ""}</label>`; }).join("")}
    </div>
    <div class="field ${S.font === "custom" ? "" : "hidden"}" id="customFontWrap" style="margin-top:8px">
      <label for="customFont">Name einer auf deinem Rechner installierten Schrift</label>
      <input id="customFont" value="${S.customFont || ""}" placeholder="z. B. Calibri, Open Sans, Inter">
    </div>
    <div class="dgrid" style="margin-top:12px">
      ${rangeRow("r-fs", "Schriftgröße", "fontScale", 0.8, 2, 0.05, "%")}
      ${rangeRow("r-lh", "Zeilenabstand", "lineHeight", 1.2, 2.5, 0.05, "x")}
      ${rangeRow("r-ls", "Buchstabenabstand", "letterSpacing", 0, 0.25, 0.01, "em")}
      ${rangeRow("r-ws", "Wortabstand", "wordSpacing", 0, 0.6, 0.02, "em")}
    </div>
  </section>

  <section class="dsec" aria-labelledby="d-border"><h3 id="d-border">Rahmen</h3>
    <div class="dgrid">
      ${rangeRow("r-bw", "Rahmenstärke", "borderWidth", 0, 6, 1, "px")}
      ${rangeRow("r-rad", "Ecken-Rundung", "radius", 0, 28, 1, "px")}
      <div class="field"><label for="r-bs"><b>Rahmenart</b></label>
        <select id="r-bs">${[["solid", "durchgezogen"], ["dashed", "gestrichelt"], ["dotted", "gepunktet"], ["double", "doppelt"]].map(([v, l]) =>
          `<option value="${v}" ${S.borderStyle === v ? "selected" : ""}>${l}</option>`).join("")}</select></div>
      ${rangeRow("r-fw", "Fokusrahmen (Tastatur)", "focusWidth", 2, 8, 1, "px")}
      <label class="check full"><input type="checkbox" id="c-strong" ${S.strongBorders ? "checked" : ""}> Kacheln und Felder immer kräftig umranden</label>
    </div>
    <p class="hint">Die Rahmenfarbe stellst du oben unter „Eigene Farben“ ein.</p>
  </section>

  <section class="dsec" aria-labelledby="d-zoom"><h3 id="d-zoom">Zoom</h3>
    <div class="seg" role="group" aria-labelledby="d-zoom">
      ${ZOOMS.map(z => `<button type="button" class="small" data-zoom="${z}" aria-pressed="${S.zoom === z}">${Math.round(z * 100)} %</button>`).join("")}
    </div>
    <p class="hint">Vergrößert die ganze Oberfläche. Unabhängig davon kannst du oben die Schriftgröße einstellen.</p>
  </section>

  <section class="dsec" aria-labelledby="d-use"><h3 id="d-use">Bedienung</h3>
    <label class="check"><input type="checkbox" id="c-links" ${S.underlineLinks ? "checked" : ""}> Links unterstreichen</label>
    <label class="check"><input type="checkbox" id="c-targets" ${S.bigTargets ? "checked" : ""}> Große Klickflächen (mind. 48 px)</label>
    <div class="field"><label for="c-motion"><b>Animationen</b></label>
      <select id="c-motion"><option value="auto" ${S.reduceMotion === "auto" ? "selected" : ""}>wie im System eingestellt</option>
        <option value="on" ${S.reduceMotion === "on" ? "selected" : ""}>aus (Bewegung reduzieren)</option>
        <option value="off" ${S.reduceMotion === "off" ? "selected" : ""}>an</option></select></div>
  </section>

  <section class="dsec" aria-labelledby="d-keys"><h3 id="d-keys">Tastatur</h3>
    <dl class="keys">
      <dt><kbd>Tab</kbd> / <kbd>Umschalt</kbd>+<kbd>Tab</kbd></dt><dd>zum nächsten / vorherigen Element</dd>
      <dt><kbd>Enter</kbd> / <kbd>Leertaste</kbd></dt><dd>Knopf drücken, Kästchen an/aus</dd>
      <dt><kbd>←</kbd> <kbd>→</kbd></dt><dd>zwischen Reitern wechseln, Regler bewegen</dd>
      <dt><kbd>Esc</kbd></dt><dd>Fenster schließen</dd>
      <dt><kbd>Alt</kbd>+<kbd>Umschalt</kbd>+<kbd>A</kbd></dt><dd>Anzeige-Einstellungen öffnen</dd>
      <dt><kbd>Alt</kbd>+<kbd>Umschalt</kbd>+<kbd>D</kbd></dt><dd>Hell / Dunkel umschalten</dd>
      <dt><kbd>Alt</kbd>+<kbd>Umschalt</kbd>+<kbd>+</kbd> / <kbd>−</kbd> / <kbd>0</kbd></dt><dd>Zoom größer / kleiner / 100 %</dd>
      <dt><kbd>Alt</kbd>+<kbd>Umschalt</kbd>+<kbd>1</kbd>…<kbd>7</kbd></dt><dd>zu Schritt 1 bis 7 springen</dd>
    </dl>
  </section>`;

  body.querySelectorAll('input[name=theme]').forEach(r => r.onchange = () => set("theme", r.value));
  body.querySelectorAll("[data-preset]").forEach(b => b.onclick = () => { S.colors = { ...PRESETS[+b.dataset.preset][1] }; save(); apply(); syncHeader(); buildPanel(); announce(`Farbschema ${PRESETS[+b.dataset.preset][0]} aktiv`); });
  body.querySelectorAll(".colorrow").forEach(d => {
    const k = d.dataset.color; let picker = null;
    d.addEventListener("toggle", () => {
      if (d.open && !picker) {
        const cur = S.colors[k] || parseAny(getComputedStyle(root).getPropertyValue({ bg: "--bg", text: "--text", accent: "--accent", border: "--line", focus: "--focus" }[k]));
        picker = ColorPicker(d.querySelector(".cp-host"), cur, x => { S.colors[k] = x; save(); apply(); updateRow(d, x); updateContrast(); }, COLOR_LABELS[k]);
      }
    });
    d.querySelector("[data-reset]").onclick = () => { S.colors[k] = null; save(); apply(); updateRow(d, null); updateContrast(); d.open = false; picker = null; d.querySelector(".cp-host").innerHTML = ""; };
  });
  body.querySelectorAll('input[name=font]').forEach(r => r.onchange = () => { set("font", r.value); $("#customFontWrap").classList.toggle("hidden", r.value !== "custom"); });
  $("#customFont").oninput = e => set("customFont", e.target.value);
  body.querySelectorAll("input[type=range][data-path]").forEach(r => r.oninput = () => {
    set(r.dataset.path, +r.value); const t = fmtVal(r.value, r.dataset.fmt); r.nextElementSibling.textContent = t; r.setAttribute("aria-valuetext", t); });
  $("#r-bs").onchange = e => set("borderStyle", e.target.value);
  $("#c-strong").onchange = e => set("strongBorders", e.target.checked);
  $("#c-links").onchange = e => set("underlineLinks", e.target.checked);
  $("#c-targets").onchange = e => set("bigTargets", e.target.checked);
  $("#c-motion").onchange = e => set("reduceMotion", e.target.value);
  body.querySelectorAll("[data-zoom]").forEach(b => b.onclick = () => setZoom(+b.dataset.zoom));
  updateContrast();
}
function updateRow(d, x) { d.querySelector(".sw").style.background = x || `var(${{ bg: "--bg", text: "--text", accent: "--accent", border: "--line", focus: "--focus" }[d.dataset.color]})`; d.querySelector("code").textContent = x || "Standard"; }
function updateContrast() {
  const box = $("#contrastBox"); if (!box) return;
  const cs = getComputedStyle(root), g = v => parseAny(cs.getPropertyValue(v));
  const rows = [["Text auf Hintergrund", g("--text"), g("--bg"), 4.5], ["Text auf Feldern", g("--text"), g("--panel"), 4.5],
    ["Grauer Hinweistext", g("--muted"), g("--panel"), 4.5], ["Knopfbeschriftung", g("--on-accent"), g("--accent"), 4.5],
    ["Rahmen", g("--line"), g("--panel"), 3], ["Fokusrahmen", g("--focus"), g("--bg"), 3]];
  box.innerHTML = `<b>Kontrast-Prüfung (WCAG)</b>` + rows.map(([n, a, b, need]) => {
    if (!a || !b) return ""; const r = contrast(a, b), aaa = need === 4.5 ? 7 : 4.5;
    const cls = r >= aaa ? "good" : r >= need ? "good" : "bad", lab = r >= aaa ? "AAA ✓" : r >= need ? "AA ✓" : "zu schwach ✗";
    return `<div><span>${n}</span><span><b>${r.toFixed(1)} : 1</b> <span class="badge ${cls}">${lab}</span></span></div>`; }).join("");
}

// ------------------------------------------------------------ Kopfzeile: Zoom & Hell/Dunkel
function setZoom(z) { set("zoom", Math.round(clamp(z, 0.5, 3) * 100) / 100); announce(`Zoom ${Math.round(S.zoom * 100)} Prozent`);
  document.querySelectorAll("[data-zoom]").forEach(b => b.setAttribute("aria-pressed", +b.dataset.zoom === S.zoom)); }
function stepZoom(dir) { const i = ZOOMS.findIndex(z => z >= S.zoom - 0.001); const n = dir > 0 ? ZOOMS[Math.min(ZOOMS.length - 1, (ZOOMS[i] > S.zoom + 0.001 ? i : i + 1))] : ZOOMS[Math.max(0, i - 1)]; setZoom(dir === 0 ? 1 : n); }
function effectiveDark() { return S.colors.bg ? lum(hexToRgb(S.colors.bg)) < 0.2 : root.dataset.theme === "dark"; }
function toggleTheme() {
  const goDark = !effectiveDark();
  if (S.colors.bg || S.colors.text) {   // eigene Farben würden Hell/Dunkel überdecken → ausschalten
    S.colors = { ...S.colors, bg: null, text: null, border: null };
    announce("Eigene Hintergrund- und Textfarbe ausgeschaltet.");
  }
  set("theme", goDark ? "dark" : "light");
  announce(goDark ? "Dunkler Modus" : "Heller Modus");
  document.querySelectorAll('input[name=theme]').forEach(r => r.checked = r.value === S.theme);
}
function syncHeader() {
  const o = document.getElementById("zoomVal"); if (o) o.textContent = Math.round(S.zoom * 100) + " %";
  const t = document.getElementById("btnTheme");
  if (t) { const dark = effectiveDark(); t.setAttribute("aria-pressed", dark); t.innerHTML = dark ? "🌙 <span>Dunkel</span>" : "☀️ <span>Hell</span>";
    t.setAttribute("aria-label", `Dunkler Modus ${dark ? "an" : "aus"}`); }
  updateContrast();
}
function announce(msg) { const s = document.getElementById("srStatus"); if (s) { s.textContent = ""; setTimeout(() => s.textContent = msg, 30); } }

document.addEventListener("DOMContentLoaded", () => {
  syncHeader();
  $("#zoomOut").onclick = () => stepZoom(-1);
  $("#zoomIn").onclick = () => stepZoom(1);
  $("#zoomVal").closest("button").onclick = () => stepZoom(0);
  $("#btnTheme").onclick = toggleTheme;
  const dlg = $("#dlgDisplay");
  $("#btnDisplay").onclick = () => { buildPanel(); dlg.showModal(); };
  $("#btnDisplayReset").onclick = () => { if (!confirm("Alle Anzeige-Einstellungen zurücksetzen?")) return; S = structuredClone(DEFAULTS); save(); apply(); syncHeader(); buildPanel(); announce("Anzeige zurückgesetzt"); };
  document.addEventListener("keydown", e => {
    if (!(e.altKey && e.shiftKey) || e.ctrlKey || e.metaKey) return;
    const c = e.code, k = e.key;
    if (c === "KeyA") { e.preventDefault(); dlg.open ? dlg.close() : $("#btnDisplay").click(); }
    else if (c === "KeyD") { e.preventDefault(); toggleTheme(); }
    else if (["Equal", "BracketRight", "NumpadAdd"].includes(c) || k === "+") { e.preventDefault(); stepZoom(1); }
    else if (["Minus", "Slash", "NumpadSubtract"].includes(c) || k === "-" || k === "_") { e.preventDefault(); stepZoom(-1); }
    else if (c === "Digit0" || c === "Numpad0" || k === "=") { e.preventDefault(); stepZoom(0); }
    else if (/^Digit[1-7]$/.test(c)) { const sec = document.getElementById("s" + c.slice(5)); if (sec && !sec.classList.contains("hidden")) { e.preventDefault(); const h = sec.querySelector("h2"); h.tabIndex = -1; h.focus(); h.scrollIntoView({ block: "start" }); } }
  });
});
window.R2SDisplay = { announce, apply };
})();
