// repo2social · Hilfe „Über“ / „About“ – Markdown-Anzeige mit Volltextsuche · MIT · (c) 2026 schelter87
(() => {
"use strict";
const $ = (s, el = document) => el.querySelector(s), $$ = (s, el = document) => [...el.querySelectorAll(s)];
const UI = {
  "de": { title: "Über repo2social", sub: "Über", toc: "Inhalt", back: "← Zurück zur App", search: "Hilfe durchsuchen", ph: "z. B. Twitch, Datenschutz, Lizenz, Tastatur …",
    scope: "Bereich", all: "Alles", faq: "FAQ", doc: "Dokumentation", hits: n => n === 1 ? "1 Treffer" : `${n} Treffer`, none: "Keine Treffer. Versuche ein anderes Wort.", lang: "Sprache", html: "de", skip: "Zum Inhalt springen" },
  "de-einfach": { title: "Über repo2social (Einfache Sprache)", sub: "Über", toc: "Inhalt", back: "← Zurück zum Programm", search: "Suchen", ph: "Wort eingeben, z. B. Twitch",
    scope: "Wo suchen?", all: "Überall", faq: "Fragen", doc: "Anleitung", hits: n => n === 1 ? "1 Treffer gefunden" : `${n} Treffer gefunden`, none: "Nichts gefunden. Probiere ein anderes Wort.", lang: "Sprache", html: "de", skip: "Zum Inhalt springen" },
  "en": { title: "About repo2social", sub: "About", toc: "Contents", back: "← Back to the app", search: "Search help", ph: "e.g. Twitch, privacy, license, keyboard …",
    scope: "Section", all: "Everything", faq: "FAQ", doc: "Documentation", hits: n => n === 1 ? "1 result" : `${n} results`, none: "No results. Try another word.", lang: "Language", html: "en", skip: "Skip to content" },
};
const KEYS = new Set(["Tab", "Enter", "Esc", "Alt", "Umschalt", "Shift", "Strg", "Ctrl", "Leertaste", "Space", "←", "→", "+", "−", "0", "1", "7", "…", "A", "C", "D"]);
const FAQ_RX = /^(häufige fragen|faq)/i, DOC_RX = /^(dokumentation|anleitung|documentation)/i;
let LANG = new URLSearchParams(location.search).get("lang") || localStorage.getItem("aboutLang") || (navigator.language.startsWith("de") ? "de" : "en");
if (!UI[LANG]) LANG = "de";
let MD = "", VERSION = "";
const esc = s => s.replace(/[&<>"']/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
const norm = s => s.toLowerCase().normalize("NFKD").replace(/[̀-ͯ]/g, "").replace(/ß/g, "ss");
const slug = s => norm(s).replace(/[^a-z0-9]+/g, "-").replace(/^-|-$/g, "");

function inline(s) {
  s = esc(s.replace(/\{\{VERSION\}\}/g, VERSION));
  s = s.replace(/`([^`]+)`/g, (_, c) => KEYS.has(c) ? `<kbd>${c}</kbd>` : `<code>${c}</code>`);
  s = s.replace(/\*\*([^*]+)\*\*/g, "<strong>$1</strong>").replace(/(^|[^*])\*([^*]+)\*/g, "$1<em>$2</em>").replace(/_\(([^)]+)\)_/g, "<em>($1)</em>");
  s = s.replace(/\[([^\]]+)\]\(((?:https?:\/\/|\/)[^)\s]+)\)/g, (_, t, u) => `<a href="${u}"${u.startsWith("http") ? ' target="_blank" rel="noopener"' : ""}>${t}</a>`);
  return s;
}
function blocks(lines) {   // Absätze, Listen, Tabellen, Zitate
  let out = "", i = 0;
  while (i < lines.length) {
    const l = lines[i];
    if (!l.trim()) { i++; continue; }
    if (/^\|/.test(l)) {
      const rows = []; while (i < lines.length && /^\|/.test(lines[i])) rows.push(lines[i++]);
      const cells = r => r.replace(/^\||\|$/g, "").split("|").map(c => c.trim());
      const head = cells(rows[0]), body = rows.slice(2).map(cells);
      out += `<table><thead><tr>${head.map(h => `<th scope="col">${inline(h)}</th>`).join("")}</tr></thead><tbody>${body.map(r => `<tr>${r.map(c => `<td>${inline(c)}</td>`).join("")}</tr>`).join("")}</tbody></table>`;
      continue;
    }
    if (/^\s*[-*] /.test(l) || /^\s*\d+\. /.test(l)) {
      const ordered = /^\s*\d+\. /.test(l), items = [];
      while (i < lines.length && (ordered ? /^\s*\d+\. /.test(lines[i]) : /^\s*[-*] /.test(lines[i]))) items.push(lines[i++].replace(/^\s*([-*]|\d+\.) /, ""));
      out += `<${ordered ? "ol" : "ul"}>${items.map(t => `<li>${inline(t)}</li>`).join("")}</${ordered ? "ol" : "ul"}>`;
      continue;
    }
    if (/^> /.test(l)) { const q = []; while (i < lines.length && /^> /.test(lines[i])) q.push(lines[i++].slice(2)); out += `<blockquote><p>${q.map(inline).join("<br>")}</p></blockquote>`; continue; }
    const p = []; while (i < lines.length && lines[i].trim() && !/^(\||\s*[-*] |\s*\d+\. |> )/.test(lines[i])) p.push(lines[i++]);
    out += `<p>${p.map(inline).join("<br>")}</p>`;
  }
  return out;
}
function parse(md) {   // → [{title, id, kind, intro, subs:[{title,id,body,faq}]}]
  const secs = []; let sec = null, sub = null;
  for (const line of md.split("\n")) {
    let m;
    if ((m = line.match(/^# (.+)/))) { sec = { title: m[1].trim(), id: "s-" + slug(m[1]), intro: [], subs: [] }; secs.push(sec); sub = null;
      sec.kind = FAQ_RX.test(sec.title) ? "faq" : DOC_RX.test(sec.title) ? "doc" : "other"; continue; }
    if (!sec) continue;
    if ((m = line.match(/^#{2,3} (.+)/))) { sub = { title: m[1].replace(/\{\{VERSION\}\}/g, VERSION).trim(), lines: [], faq: line.startsWith("###") }; sub.id = sec.id + "-" + slug(sub.title); sec.subs.push(sub); continue; }
    (sub ? sub.lines : sec.intro).push(line);
  }
  return secs;
}

function render(q = "") {
  const u = UI[LANG], scope = $("#aScope").value, secs = parse(MD);
  const toks = norm(q).split(/\s+/).filter(t => t.length > 1);
  const match = txt => toks.every(t => norm(txt).includes(t));
  let hits = [], html = "";
  for (const s of secs) {
    const inScope = scope === "all" || (scope === "faq" ? s.kind === "faq" : scope === "doc" ? s.kind === "doc" : true);
    if (toks.length && !inScope) continue;
    const intro = s.intro.join("\n"), introHit = toks.length && match(s.title + " " + intro);
    const subs = s.subs.map(b => ({ ...b, hit: !toks.length || match(s.title + " " + b.title + " " + b.lines.join(" ")) }));
    if (toks.length && !introHit && !subs.some(b => b.hit)) continue;
    html += `<section class="asec" id="${s.id}" aria-labelledby="${s.id}-h"><h2 id="${s.id}-h" tabindex="-1">${inline(s.title)}</h2>`;
    if (!toks.length || introHit) html += `<div class="ablock">${blocks(s.intro)}</div>`;
    for (const b of subs) {
      if (!b.hit) continue;
      if (toks.length) hits.push({ id: b.id, title: b.title, sec: s.title });
      const body = blocks(b.lines);
      html += b.faq && s.kind === "faq"
        ? `<details class="ablock faq" id="${b.id}" ${toks.length ? "open" : ""}><summary><h3>${inline(b.title)}</h3></summary>${body}</details>`
        : `<div class="ablock" id="${b.id}"><h3 tabindex="-1">${inline(b.title)}</h3>${body}</div>`;
    }
    if (introHit && !subs.some(b => b.hit)) hits.push({ id: s.id, title: s.title, sec: "" });
    html += `</section>`;
  }
  $("#aBody").innerHTML = html || `<p class="asec">${u.none}</p>`;
  if (toks.length) markAll($("#aBody"), toks);
  $("#aCount").textContent = toks.length ? (hits.length ? u.hits(hits.length) : u.none) : "";
  $("#aHits").innerHTML = toks.length ? hits.slice(0, 30).map(h => `<li><a href="#${h.id}" data-go="${h.id}">${esc(h.title)}</a>${h.sec ? ` <span class="muted small">– ${esc(h.sec)}</span>` : ""}</li>`).join("") : "";
  $$("[data-go]").forEach(a => a.onclick = e => { e.preventDefault(); go(a.dataset.go); });
  $("#toc").innerHTML = secs.map(s => `<li><a href="#${s.id}" data-toc="${s.id}">${inline(s.title)}</a></li>`).join("");
  $$("[data-toc]").forEach(a => a.onclick = e => { e.preventDefault(); if (!document.getElementById(a.dataset.toc)) { $("#aSearch").value = ""; render(); } go(a.dataset.toc); });
}
function go(id) {
  const el = document.getElementById(id); if (!el) return;
  if (el.tagName === "DETAILS") el.open = true;
  const f = el.querySelector(":scope > summary") || el.querySelector("h2, h3") || el;
  if (f.tagName !== "SUMMARY") f.tabIndex = -1;
  el.scrollIntoView({ block: "start" }); f.focus({ preventScroll: true });
  history.replaceState(null, "", "#" + id);
}
function markAll(root, toks) {
  const walker = document.createTreeWalker(root, NodeFilter.SHOW_TEXT), nodes = [];
  while (walker.nextNode()) nodes.push(walker.currentNode);
  for (const n of nodes) {
    const t = n.nodeValue, nt = norm(t); if (nt.length !== t.length) continue;   // Sicherheit: nur wenn Positionen übereinstimmen
    const ranges = []; toks.forEach(k => { let i = 0; while ((i = nt.indexOf(k, i)) >= 0) { ranges.push([i, i + k.length]); i += k.length; } });
    if (!ranges.length) continue;
    ranges.sort((a, b) => a[0] - b[0]);
    const frag = document.createDocumentFragment(); let pos = 0;
    for (const [a, b] of ranges) { if (a < pos) continue; frag.append(t.slice(pos, a)); const m = document.createElement("mark"); m.textContent = t.slice(a, b); frag.append(m); pos = b; }
    frag.append(t.slice(pos)); n.replaceWith(frag);
  }
}
function applyUI() {
  const u = UI[LANG];
  document.documentElement.lang = u.html; document.title = u.title;
  document.body.classList.toggle("lang-simple", LANG === "de-einfach");
  $("#aTitle").textContent = u.title; $("#hdrSub").textContent = u.sub; $("#tocTitle").textContent = u.toc; $("#lnkBack").textContent = u.back;
  $("#aSearchLbl").textContent = u.search; $("#aSearch").placeholder = u.ph; $("#aScopeLbl").textContent = u.scope; $("#langLegend").textContent = u.lang;
  $(".skip").textContent = u.skip;
  const o = $("#aScope").options; o[0].text = u.all; o[1].text = u.faq; o[2].text = u.doc;
  $$("input[name=alang]").forEach(r => r.checked = r.value === LANG);
}
async function load(lang) {
  LANG = lang; localStorage.setItem("aboutLang", lang); applyUI();
  MD = await (await fetch(`/static/about/${lang}.md`, { cache: "no-cache" })).text();
  render($("#aSearch").value);
  if (location.hash.length > 1 && document.getElementById(location.hash.slice(1))) go(location.hash.slice(1));
}
let tm;
$("#aSearch").addEventListener("input", e => { clearTimeout(tm); tm = setTimeout(() => render(e.target.value), 180); });
$("#aSearch").addEventListener("keydown", e => { if (e.key === "Enter") { e.preventDefault(); const a = $("#aHits a"); if (a) go(a.dataset.go); }
  if (e.key === "Escape") { e.target.value = ""; render(); } });
$("#aScope").addEventListener("change", () => render($("#aSearch").value));
$$("input[name=alang]").forEach(r => r.addEventListener("change", () => { load(r.value); window.R2SDisplay?.announce(r.parentElement.textContent.trim()); }));
fetch("/api/meta").then(r => r.json()).then(m => { VERSION = m.version || ""; }).catch(() => {}).finally(() => load(LANG));
})();
