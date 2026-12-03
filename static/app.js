// repo2social – Oberfläche (Vanilla JS, keine Abhängigkeiten) · MIT · (c) 2026 schelter87
const $ = (s, el = document) => el.querySelector(s);
const $$ = (s, el = document) => [...el.querySelectorAll(s)];
const esc = s => String(s ?? "").replace(/[&<>"']/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
const S = { meta: null, project: null, selection: [], filter: "all", enabled: new Set(), scan: null, polling: null,
            queue: [], tab: "index", folder: "", sitemap: null };
const LS = { get(k, d) { try { return JSON.parse(localStorage.getItem(k)) ?? d; } catch { return d; } },
             set(k, v) { try { localStorage.setItem(k, JSON.stringify(v)); } catch {} } };
const announce = m => window.R2SDisplay?.announce(m);

async function api(path, opts = {}) {
  const o = { ...opts };
  if (o.json !== undefined) { o.method = o.method || "POST"; o.headers = { "Content-Type": "application/json" }; o.body = JSON.stringify(o.json); delete o.json; }
  const r = await fetch(path, o);
  const d = await r.json().catch(() => ({}));
  if (!r.ok) throw new Error(d.error || d.detail || `Fehler ${r.status}`);
  return d;
}
function toast(msg, ms = 3500) { const t = $("#toast"); t.textContent = msg; t.classList.add("show"); clearTimeout(t._h); t._h = setTimeout(() => t.classList.remove("show"), ms); }
function show(id, on = true) { $(id).classList.toggle("hidden", !on); }
function busy(btn, on, label) { if (!btn) return; if (on) { btn._t = btn.innerHTML; btn.disabled = true; btn.setAttribute("aria-busy", "true"); btn.innerHTML = label || "…"; }
  else { btn.disabled = false; btn.removeAttribute("aria-busy"); btn.innerHTML = btn._t; } }
const fileUrl = f => `/files/${S.project.id}/${f}`;
function focusStep(n) { const h = $(`#s${n} h2`); if (!h) return; h.tabIndex = -1; h.focus({ preventScroll: true }); h.scrollIntoView({ block: "start", behavior: "smooth" }); }
const FLAG = { de: "🇩🇪", en: "🇬🇧", fr: "🇫🇷", es: "🇪🇸", nl: "🇳🇱", it: "🇮🇹" };
const LANGNAME = { de: "Deutsch", en: "Englisch", fr: "Französisch", es: "Spanisch", nl: "Niederländisch", it: "Italienisch" };
function langBadge(code, label) {
  if (!code) return `<span class="badge">${esc(label || "Sprache unklar")}</span>`;
  return `<span class="badge"><span aria-hidden="true">${FLAG[code] || "🌐"}</span> ${esc(label || LANGNAME[code] || code)}</span>`;
}

// ------------------------------------------------------------ Start
async function init() {
  S.meta = await api("/api/meta");
  S.enabled = new Set(LS.get("enabled", S.meta.platforms.filter(p => p.configured && !p.manual).map(p => p.id)));
  updateAI();
  const last = location.hash.slice(1);
  if (last) loadProject(last).catch(() => {});
}
function updateAI() { $("#aiHint").textContent = S.meta.ai ? `KI: ${S.meta.ai}` : "KI nicht eingerichtet (🔑 Konten → KI)"; $("#btnAI").disabled = !S.meta.ai; }

// ============================================================ 1. Suche & Quellen
$("#scanForm").addEventListener("submit", async e => {
  e.preventDefault();
  const btn = e.submitter; busy(btn, true, "Suche …"); announce("Suche läuft");
  try { renderScan(await api("/api/scan", { json: { query: $("#scanInput").value } })); }
  catch (err) { $("#scanResult").innerHTML = `<p class="badge bad" role="alert">${esc(err.message)}</p>`; }
  finally { busy(btn, false); }
});

function renderScan(d) {
  S.scan = d;
  const box = $("#scanResult");
  if (d.type === "user") {
    if (!d.repos.length) { box.innerHTML = `<p role="status">Keine öffentlichen Repos bei <b>${esc(d.user)}</b> gefunden.</p>`; return; }
    const withIdx = d.repos.filter(r => r.index_files.length).length;
    box.innerHTML = `<p role="status"><b>${d.repos.length}</b> Repos bei <b>${esc(d.user)}</b>, davon ${withIdx} mit <code>index.html</code>. Wähle eines aus:</p>
      <ul class="repos">${d.repos.map(r => `<li><button type="button" class="repo" data-r="${esc(r.full_name)}">
        <b>${esc(r.name)}</b><p>${esc(r.description || "–")}</p>
        <span class="badge">★ ${r.stars}</span>${r.has_pages ? '<span class="badge good">Live-Seite</span>' : ""}
        ${r.index_files.length ? `<span class="badge">${r.index_files.length}× index.html</span>` : ""}
        ${r.sitemaps?.length ? `<span class="badge">sitemap.xml</span>` : ""}${r.fork ? '<span class="badge">Fork</span>' : ""}</button></li>`).join("")}</ul>`;
    $$(".repo", box).forEach(el => el.onclick = async () => {
      $("#scanInput").value = el.dataset.r; busy(el, true, `Lade ${esc(el.dataset.r)} …`);
      try { renderScan(await api("/api/scan", { json: { query: el.dataset.r } })); $("#srcTabs [aria-selected=true]")?.focus(); }
      catch (err) { toast(err.message); busy(el, false); }
    });
    return;
  }
  // ---- einzelnes Repo
  const r = d.repo;
  S.folder = ""; S.sitemap = null;
  S.queue = [];
  const first = d.index_files[0];
  if (first) S.queue.push(first.pages_url ? srcPages(first.path, first.pages_url) : srcLocal(first.path));
  else S.queue.push({ key: "gh:" + r.url, mode: "github", url: r.url, label: "GitHub: Repo-Startseite" });
  S.tab = d.index_files.length ? "index" : "github";

  const tabs = [["github", "🐙 GitHub-Seite"], ["index", "📄 index.html", d.index_files.length], ["sitemap", "🗺 sitemap.xml", d.sitemaps.length],
                ["folder", "📁 Ordner"], ["url", "🔗 Eigene Adresse"]];
  box.innerHTML = repoHead(r) + `
    <fieldset class="srcpick"><legend>Was soll angeschaut werden?</legend>
      <div class="tabs" role="tablist" id="srcTabs" aria-label="Was soll angeschaut werden?">
        ${tabs.map(([id, l, n]) => `<button type="button" role="tab" id="tab-${id}" data-tab="${id}" aria-controls="srcPanel"
          aria-selected="${S.tab === id}" tabindex="${S.tab === id ? 0 : -1}">${l}${n !== undefined ? `<span class="count" aria-label="${n} gefunden">${n}</span>` : ""}</button>`).join("")}
      </div>
      <div role="tabpanel" id="srcPanel" tabindex="0"></div>
    </fieldset>
    <h3 id="qh">Diese Seiten werden fotografiert <span class="muted small" id="qcount"></span></h3>
    <ul class="queue" id="queue" aria-labelledby="qh"></ul>
    <p class="hint">Pro Seite entstehen 7 bis 14 Bilder (3 Bildschirmgrößen, bei zweisprachigen Seiten beide Sprachen). Rechne mit etwa 10–20 Sekunden pro Seite.</p>
    <div class="row"><button type="button" class="primary big" id="btnStart">📸 Screenshots erstellen</button></div>`;
  const tl = $("#srcTabs");
  tl.addEventListener("click", e => { const t = e.target.closest("[role=tab]"); if (t) selectTab(t.dataset.tab); });
  tl.addEventListener("keydown", e => {
    const all = $$("[role=tab]", tl), i = all.indexOf(document.activeElement);
    const n = { ArrowRight: i + 1, ArrowLeft: i - 1, Home: 0, End: all.length - 1 }[e.key];
    if (n === undefined) return; e.preventDefault(); const t = all[(n + all.length) % all.length]; selectTab(t.dataset.tab); t.focus();
  });
  $("#btnStart").onclick = startProject;
  selectTab(S.tab); renderQueue();
}
const repoHead = r => `<div class="repohead">${r.avatar ? `<img src="${esc(r.avatar)}" alt="">` : ""}<div><b>${esc(r.full_name)}</b>
  <div class="muted small">${esc(r.description || "")}</div>
  <span class="badge">★ ${r.stars}</span>${r.language ? `<span class="badge">${esc(r.language)}</span>` : ""}${r.license ? `<span class="badge">${esc(r.license)}</span>` : ""}${r.has_pages ? '<span class="badge good">GitHub Pages aktiv</span>' : ""}</div></div>`;

function selectTab(id) {
  S.tab = id;
  $$("#srcTabs [role=tab]").forEach(t => { const on = t.dataset.tab === id; t.setAttribute("aria-selected", on); t.tabIndex = on ? 0 : -1; });
  const p = $("#srcPanel"); p.setAttribute("aria-labelledby", "tab-" + id);
  ({ github: panelGithub, index: panelIndex, sitemap: panelSitemap, folder: panelFolder, url: panelUrl })[id](p);
}

// ---- Quellen-Bausteine
const srcLocal = (path, label) => ({ key: "local:" + path, mode: "local", path, label: label || `${path} (aus dem Repo)` });
const srcPages = (path, url, label) => ({ key: "url:" + url, mode: "pages", path, url, label: label || `${path} (live)` });
const ghUrl = (kind, path = "") => { const r = S.scan.repo; return `${r.url}${kind ? `/${kind}/${r.default_branch}` : ""}${path ? "/" + path : ""}`; };
function pagesUrlFor(path) {
  const pg = S.scan.pages; if (!pg?.url) return null;
  const src = (pg.path || "/").replace(/^\/|\/$/g, ""); let p = path;
  if (src) { if (!p.startsWith(src + "/")) return null; p = p.slice(src.length + 1); }
  return pg.url.replace(/\/?$/, "/") + p.replace(/index\.html$/, "");
}
function addSrc(s) {
  if (S.queue.some(q => q.key === s.key)) { toast("Ist schon in der Liste."); return; }
  S.queue.push(s); renderQueue(); announce(`Hinzugefügt: ${s.label}. ${S.queue.length} Seiten in der Liste.`);
}
function renderQueue() {
  $("#qcount").textContent = `(${S.queue.length})`;
  const MODE = { local: "aus Repo", pages: "live", github: "GitHub", url: "Adresse", site: "hochgeladen" };
  $("#queue").innerHTML = S.queue.map((q, i) => `<li><span class="badge">${MODE[q.mode]}</span><span class="grow">${esc(q.label)}</span>
    <button type="button" class="small" data-qrm="${i}" aria-label="Entfernen: ${esc(q.label)}">✕ entfernen</button></li>`).join("")
    || `<li class="muted">Noch nichts ausgewählt. Wähle oben einen Reiter und klicke auf „+ Hinzufügen“.</li>`;
  $$("[data-qrm]").forEach(b => b.onclick = () => { const q = S.queue.splice(+b.dataset.qrm, 1)[0]; renderQueue(); announce(`Entfernt: ${q.label}`);
    ($("#queue button") || $("#srcPanel")).focus(); });
}
const addBtn = (label, data) => `<button type="button" class="small" ${data} aria-label="Hinzufügen: ${esc(label)}">+ Hinzufügen</button>`;

function panelGithub(p) {
  const r = S.scan.repo, rows = [
    ["Repo-Startseite mit README", r.url, "github"],
    ["Releases (neueste Versionen)", r.url + "/releases", "github"],
    ...(S.scan.pages?.url ? [["Live-Seite (GitHub Pages)", S.scan.pages.url, "pages"]] : []),
    ...(r.homepage ? [["Homepage aus den Repo-Infos", r.homepage, "url"]] : []),
  ];
  p.innerHTML = `<p class="hint">Fotografiert die Seite so, wie sie auf github.com bzw. im Netz aussieht.</p>
    <ul class="srcrows">${rows.map(([l, u, m], i) => `<li><span class="grow"><b>${esc(l)}</b><br><span class="muted small">${esc(u)}</span></span>
      ${addBtn(l, `data-gh="${i}"`)}</li>`).join("")}</ul>`;
  $$("[data-gh]", p).forEach(b => b.onclick = () => { const [l, u, m] = rows[+b.dataset.gh]; addSrc({ key: "url:" + u, mode: m, url: u, label: (m === "github" ? "GitHub: " : "") + l }); });
}

function srcSelect(id, path, pagesUrl, label) {
  return `<label class="sr-only" for="${id}">Darstellung für ${esc(label)}</label><select id="${id}">
    ${pagesUrl ? `<option value="pages">Live-Seite</option>` : ""}<option value="local">aus dem Repo darstellen</option></select>`;
}
function panelIndex(p) {
  const f = S.scan.index_files;
  if (!f.length) { p.innerHTML = `<p>In diesem Repo gibt es keine <code>index.html</code>. Probiere den Reiter „📁 Ordner“ oder „🐙 GitHub-Seite“.</p>`; return; }
  p.innerHTML = `<ul class="srcrows">${f.map((x, i) => `<li>
    <span class="grow"><code>${esc(x.path)}</code> ${langBadge(x.lang, x.lang_label)}<br><span class="muted small">${esc(x.title || "")}</span></span>
    ${srcSelect("im" + i, x.path, x.pages_url, x.path)} ${addBtn(x.path, `data-ix="${i}"`)}</li>`).join("")}</ul>`;
  $$("[data-ix]", p).forEach(b => b.onclick = () => { const x = f[+b.dataset.ix]; addSrc($("#im" + b.dataset.ix).value === "pages" ? srcPages(x.path, x.pages_url) : srcLocal(x.path)); });
}

function panelSitemap(p) {
  const sm = S.scan.sitemaps;
  if (!sm.length) { p.innerHTML = `<p>Keine <code>sitemap.xml</code> im Repo gefunden.</p>`; return; }
  p.innerHTML = `<div class="row wrap"><div class="field grow"><label for="smSel">Sitemap</label>
      <select id="smSel">${sm.map(s => `<option ${S.sitemap?.path === s ? "selected" : ""}>${esc(s)}</option>`).join("")}</select></div>
      <button type="button" id="smLoad">Sitemap lesen</button></div><div id="smBody" aria-live="polite"></div>`;
  $("#smLoad").onclick = () => loadSitemap($("#smSel").value);
  if (S.sitemap) renderSitemap(); else if (sm.length === 1) loadSitemap(sm[0]);
}
async function loadSitemap(path) {
  const b = $("#smLoad"); busy(b, true, "lese …");
  try { S.sitemap = { path, ...(await api("/api/sitemap", { json: { repo: S.scan.repo.full_name, path } })) }; renderSitemap(); }
  catch (e) { $("#smBody").innerHTML = `<p class="badge bad" role="alert">${esc(e.message)}</p>`; }
  finally { busy(b, false); }
}
function renderSitemap() {
  const s = S.sitemap, box = $("#smBody");
  if (s.kind === "index") {
    box.innerHTML = `<p>Das ist ein Sitemap-Verzeichnis mit ${s.entries.length} weiteren Sitemaps:</p><ul class="srcrows">${s.entries.map((e, i) =>
      `<li><span class="grow">${esc(e.loc)}</span>${e.local_path ? `<button type="button" class="small" data-smo="${i}">öffnen</button>` : `<span class="muted small">nicht im Repo</span>`}</li>`).join("")}</ul>`;
    $$("[data-smo]", box).forEach(b => b.onclick = () => loadSitemap(s.entries[+b.dataset.smo].local_path));
    return;
  }
  box.innerHTML = `<p>${s.entries.length} Seiten gefunden. Wähle die Seiten aus, die fotografiert werden sollen:</p>
    <div class="row wrap"><button type="button" class="small" id="smAll">alle markieren</button><button type="button" class="small" id="smNone">keine</button>
      <div class="field"><label for="smMode">Darstellung</label><select id="smMode"><option value="live">Live-Adresse aus der Sitemap</option><option value="local">aus dem Repo (falls Datei gefunden)</option></select></div></div>
    <ul class="srcrows">${s.entries.map((e, i) => `<li><label class="check grow" style="margin:0"><input type="checkbox" data-sme="${i}" ${i < 3 ? "checked" : ""}>
      <span>${esc(e.loc)}<br><span class="muted small">${e.local_path ? "Datei im Repo: " + esc(e.local_path) : "keine passende Datei im Repo"}</span></span></label></li>`).join("")}</ul>
    <div class="row"><button type="button" id="smAdd">+ Markierte hinzufügen</button></div>`;
  $("#smAll").onclick = () => $$("[data-sme]", box).forEach(c => c.checked = true);
  $("#smNone").onclick = () => $$("[data-sme]", box).forEach(c => c.checked = false);
  $("#smAdd").onclick = () => {
    const local = $("#smMode").value === "local"; let n = 0;
    $$("[data-sme]:checked", box).forEach(c => { const e = s.entries[+c.dataset.sme];
      const src = local && e.local_path ? srcLocal(e.local_path, `${e.local_path} (aus Sitemap)`) : { key: "url:" + e.loc, mode: "url", url: e.loc, label: e.loc };
      if (!S.queue.some(q => q.key === src.key)) { S.queue.push(src); n++; } });
    if (n > 8) toast(`${n} Seiten – das kann einige Minuten dauern.`);
    renderQueue(); announce(`${n} Seiten hinzugefügt`);
  };
}

function panelFolder(p) {
  const tree = S.scan.tree, cur = S.folder, pre = cur ? cur + "/" : "";
  const kids = tree.filter(t => t.path.startsWith(pre) && !t.path.slice(pre.length).includes("/") && t.path !== cur);
  const dirs = kids.filter(t => t.type === "dir"), files = kids.filter(t => t.type === "file");
  const parts = cur ? cur.split("/") : [];
  const liveIdx = tree.some(t => t.path === pre + "index.html") ? pagesUrlFor(pre + "index.html") : null;
  p.innerHTML = `<nav class="crumbs" aria-label="Ordnerpfad"><button type="button" class="small" data-go="">📁 ${esc(S.scan.repo.name)}</button>
      ${parts.map((x, i) => `<span aria-hidden="true">/</span><button type="button" class="small" data-go="${esc(parts.slice(0, i + 1).join("/"))}" ${i === parts.length - 1 ? 'aria-current="location"' : ""}>${esc(x)}</button>`).join("")}</nav>
    <ul class="srcrows">
      <li><span class="grow"><b>Diesen Ordner auf GitHub fotografieren</b><br><span class="muted small">${esc(cur ? ghUrl("tree", cur) : S.scan.repo.url)}</span></span>${addBtn("Ordneransicht " + (cur || "Wurzel"), 'id="fGh"')}</li>
      ${liveIdx ? `<li><span class="grow"><b>Ordner als Live-Seite</b><br><span class="muted small">${esc(liveIdx)}</span></span>${addBtn("Live-Ordner " + cur, 'id="fLive"')}</li>` : ""}
      ${dirs.map(d => `<li><button type="button" class="grow" style="text-align:left" data-go="${esc(d.path)}" aria-label="Ordner ${esc(d.path.split("/").pop())} öffnen">📁 ${esc(d.path.split("/").pop())}</button></li>`).join("")}
      ${files.map((f, i) => { const name = f.path.split("/").pop(), html = /\.html?$/i.test(name), icon = html ? "🌐" : /\.(png|jpe?g|gif|webp|svg)$/i.test(name) ? "🖼" : "📄";
        return `<li><span class="grow"><span aria-hidden="true">${icon}</span> ${esc(name)}</span>
          ${html ? `${srcSelect("ff" + i, f.path, pagesUrlFor(f.path), name)} ${addBtn(name, `data-fh="${i}"`)}`
                 : `<button type="button" class="small" data-fg="${i}" aria-label="Auf GitHub fotografieren: ${esc(name)}">+ GitHub-Ansicht</button>`}</li>`; }).join("")}
    </ul>${!dirs.length && !files.length ? `<p class="muted">Dieser Ordner enthält keine anzeigbaren Dateien.</p>` : ""}
    ${S.scan.tree_truncated ? `<p class="hint">Sehr großes Repo: es werden nur die ersten 5000 Einträge angezeigt.</p>` : ""}`;
  $$("[data-go]", p).forEach(b => b.onclick = () => { S.folder = b.dataset.go; panelFolder(p); ($(`[aria-current]`, p) || $("[data-go]", p)).focus(); announce(`Ordner ${S.folder || "Wurzel"}`); });
  $("#fGh").onclick = () => addSrc({ key: "url:" + (cur ? ghUrl("tree", cur) : S.scan.repo.url), mode: "github", url: cur ? ghUrl("tree", cur) : S.scan.repo.url, label: `GitHub-Ordner: ${cur || "/"}` });
  $("#fLive")?.addEventListener("click", () => addSrc(srcPages(pre + "index.html", liveIdx, `${cur}/ (live)`)));
  $$("[data-fh]", p).forEach(b => b.onclick = () => { const f = files[+b.dataset.fh], pu = pagesUrlFor(f.path);
    addSrc($("#ff" + b.dataset.fh).value === "pages" ? srcPages(f.path, pu) : srcLocal(f.path)); });
  $$("[data-fg]", p).forEach(b => b.onclick = () => { const f = files[+b.dataset.fg], u = ghUrl("blob", f.path);
    addSrc({ key: "url:" + u, mode: "github", url: u, label: `GitHub-Datei: ${f.path}` }); });
}

function panelUrl(p) {
  p.innerHTML = `<p class="hint">Jede öffentliche Webseite, z. B. eine Demo, die woanders gehostet ist.</p>
    <div class="row wrap"><div class="field grow"><label for="uUrl">Adresse</label><input id="uUrl" inputmode="url" placeholder="https://…"></div>
    <div class="field grow"><label for="uLbl">Bezeichnung (optional)</label><input id="uLbl" placeholder="z. B. Demo-Seite"></div>
    <button type="button" id="uAdd">+ Hinzufügen</button></div>`;
  const add = () => { const u = $("#uUrl").value.trim(); if (!/^https?:\/\//.test(u)) { toast("Bitte eine Adresse mit https:// eingeben."); $("#uUrl").focus(); return; }
    addSrc({ key: "url:" + u, mode: "url", url: u, label: $("#uLbl").value.trim() || u }); $("#uUrl").value = ""; $("#uLbl").value = ""; $("#uUrl").focus(); };
  $("#uAdd").onclick = add; $("#uUrl").onkeydown = e => { if (e.key === "Enter") { e.preventDefault(); add(); } };
}

async function startProject() {
  if (!S.queue.length) { toast("Bitte mindestens eine Seite hinzufügen."); return; }
  const btn = $("#btnStart"); busy(btn, true, "Starte …");
  try {
    const sources = S.queue.map(({ mode, path, url, label }) => ({ mode, path, url, label }));
    const { id } = await api("/api/projects", { json: { repo: S.scan.repo.full_name, sources } });
    location.hash = id; S.selection = []; S.announcedDone = false;
    await loadProject(id); focusStep(2); announce("Screenshots werden erstellt. Das dauert einen Moment.");
  } catch (e) { toast(e.message); } finally { busy(btn, false); }
}

// ============================================================ Projekt laden / Job verfolgen
async function loadProject(id) {
  S.project = await api(`/api/projects/${id}`);
  S.selection = LS.get("sel-" + id, null) ?? [];
  followJob();
}
function followJob() {
  clearTimeout(S.polling);
  const p = S.project, j = p.job;
  const running = j && j.status === "running";
  if (j && j.kind === "create") {
    show("#s2", running || j.status === "error");
    $("#jobLog").innerHTML = j.log.slice(-14).map(l => `<li>${esc(l)}</li>`).join("") + (j.error ? `<li class="badge bad" role="alert">${esc(j.error)}</li>` : "");
    $(".progress").classList.toggle("hidden", !running);
    if (!running && j.status === "done" && S.announcedDone === false) {
      S.announcedDone = true;
      const n = p.items.filter(i => i.origin === "screenshot").length, good = p.items.filter(i => i.readability?.level === "good" && i.origin === "screenshot").length;
      setTimeout(() => { focusStep(n ? 3 : 4); announce(n ? `Fertig: ${n} Screenshots, davon ${good} gut lesbar, und 3 Grafiken.` : "Fertig: 3 Grafiken erstellt. Füge jetzt eigene Fotos oder Videos hinzu."); }, 100);
    }
  }
  if (j && j.kind === "publish") renderPublishLog();
  if (j && j.kind === "studio") studioJob(j, running);
  if (!running || j.kind === "publish") renderProject();
  if (running) S.polling = setTimeout(async () => { S.project = await api(`/api/projects/${p.id}`); followJob(); }, 1200);
}
function renderProject() {
  const p = S.project;
  if (!p.items.length && p.job?.status === "running") return;
  ["#s3", "#s4", "#s5", "#s6", "#s7"].forEach(s => show(s));
  if (!S.selection.length) {
    const card = p.items.find(i => i.format === "feed");
    const goodMobile = p.items.find(i => i.viewport === "mobile" && i.label.includes("4:5") && i.readability?.level === "good");
    S.selection = [card, goodMobile].filter(Boolean).map(i => i.id);
  }
  S.selection = S.selection.filter(id => p.items.some(i => i.id === id));
  renderFilters(); renderStudio(); renderGrids(); renderSelection(); renderLink(); renderTexts(); renderPlatforms();
  if (p.results) renderResults();
}

// ============================================================ 3. Bilder
function renderFilters() {
  const shots = S.project.items.filter(i => i.origin === "screenshot");
  const langs = [...new Set(shots.map(i => i.lang).filter(Boolean))];
  const f = [["all", "Alle"], ["good", "✅ nur gut lesbar"], ["desktop", "Desktop"], ["tablet", "Tablet"], ["mobile", "Handy"],
             ...langs.map(l => ["lang:" + l, `${FLAG[l] || ""} ${LANGNAME[l] || l}`])];
  $("#filters").innerHTML = f.map(([k, l]) => `<button type="button" aria-pressed="${S.filter === k}" data-f="${k}">${l}</button>`).join("");
  $$("#filters button").forEach(b => b.onclick = () => { S.filter = b.dataset.f; renderFilters(); renderGrids(); $(`#filters [data-f="${S.filter}"]`).focus();
    announce(`${$$("#shotGrid > li.tile").length} Screenshots angezeigt`); });
}
function passes(i) {
  const f = S.filter;
  if (f === "all") return true;
  if (f === "good") return i.readability?.level === "good" || i.readability?.level === "visual";
  if (f.startsWith("lang:")) return i.lang === f.slice(5);
  return i.viewport === f;
}
function tile(i) {
  const sel = S.selection.includes(i.id), n = S.selection.indexOf(i.id) + 1;
  const rd = i.readability, lvl = rd?.level;
  const rb = rd ? `<span class="badge ${lvl === "visual" ? "" : lvl}">${esc(rd.label)}${rd.eff ? ` · ${rd.eff} px` : ""}</span>` : "";
  const thumb = i.kind === "video" ? (i.thumb ? fileUrl(i.thumb) : "") : fileUrl(i.thumb || i.file);
  const desc = `${i.label}${i.lang ? ", " + (LANGNAME[i.lang] || i.lang) : ""}${rd ? ", " + rd.label : ""}`;
  return `<li class="tile ${sel ? "sel" : ""} ${i.origin === "card" ? "card" : ""}" data-id="${i.id}">
    <button type="button" class="pick" aria-pressed="${sel}" aria-label="${sel ? `Ausgewählt als Nummer ${n}: ` : "Auswählen: "}${esc(desc)}">${sel ? n : ""}</button>
    <button type="button" class="thumbbtn" aria-label="Groß anzeigen: ${esc(i.label)}">
      <img src="${thumb}" alt="${esc(i.alt || desc)}" loading="lazy">${i.kind === "video" ? '<span class="play" aria-hidden="true">▶</span>' : ""}</button>
    <div class="meta"><b>${esc(i.label)}</b>
      <div>${i.lang ? langBadge(i.lang) : ""}${rb}${rd?.low_contrast > 30 ? `<span class="badge ok">schwacher Kontrast</span>` : ""}
      ${i.duration ? `<span class="badge">${Math.round(i.duration)} s</span>` : ""}</div>
      ${i.source ? `<span class="muted">${esc(i.source)}</span>` : ""}</div>
    <div class="acts"><a class="btnlike small" href="${fileUrl(i.file)}?download=${encodeURIComponent(i.label || "datei")}" download aria-label="Herunterladen: ${esc(i.label)}">⬇</a>
    ${i.origin !== "card" ? `${i.origin === "screenshot" ? `<button type="button" class="small" data-card="${i.id}" aria-pressed="${S.project.card_shot === i.id}"
        aria-label="In die Grafiken einbauen: ${esc(i.label)}">${S.project.card_shot === i.id ? "★ in Grafik" : "☆ für Grafik"}</button>` : ""}
      <button type="button" class="small" data-del="${i.id}" aria-label="Löschen: ${esc(i.label)}">🗑</button>` : ""}</div>
  </li>`;
}
function renderGrids() {
  const it = S.project.items;
  $("#cardGrid").innerHTML = it.filter(i => i.origin === "card").map(tile).join("");
  const order = { good: 0, visual: 1, ok: 2, bad: 3 };
  const vis = it.filter(i => i.origin === "screenshot").filter(passes).sort((a, b) => (order[a.readability?.level] ?? 4) - (order[b.readability?.level] ?? 4));
  $("#shotGrid").innerHTML = vis.map(tile).join("") || `<li class="muted">Keine Screenshots für diesen Filter.</li>`;
  $("#upGrid").innerHTML = it.filter(i => i.origin === "upload").map(tile).join("");
  const sg = $("#studioGrid"); if (sg) sg.innerHTML = it.filter(i => i.origin === "studio").map(tile).join("") || `<li class="muted">Noch nichts erzeugt.</li>`;
  bindTiles();
}
function bindTiles() {
  $$(".tile .pick").forEach(el => el.onclick = () => toggleSel(el.closest(".tile").dataset.id, true));
  $$(".tile .thumbbtn").forEach(el => el.onclick = () => viewItem(el.closest(".tile").dataset.id));
  $$("[data-card]").forEach(b => b.onclick = () => useForCard(b.dataset.card, b));
  $$("[data-del]").forEach(b => b.onclick = () => delItem(b.dataset.del));
}
function toggleSel(id, refocus) {
  const k = S.selection.indexOf(id);
  k >= 0 ? S.selection.splice(k, 1) : S.selection.push(id);
  saveSel(); renderGrids(); renderSelection(); renderPlatforms();
  announce(k >= 0 ? `Abgewählt. ${S.selection.length} ausgewählt.` : `Ausgewählt als Nummer ${S.selection.length}.`);
  if (refocus) $(`.tile[data-id="${id}"] .pick`)?.focus();
}
const saveSel = () => LS.set("sel-" + S.project.id, S.selection);
function viewItem(id) {
  const i = S.project.items.find(x => x.id === id);
  $("#viewBody").innerHTML = i.kind === "video" ? `<video src="${fileUrl(i.file)}" controls autoplay></video>` : `<img src="${fileUrl(i.file)}" alt="${esc(i.alt || i.label)}">`;
  $("#dlgView").showModal();
}
async function useForCard(id, btn) {
  busy(btn, true, "…"); announce("Grafiken werden neu erstellt");
  try {
    const oldCards = S.project.items.filter(i => i.origin === "card").map(i => i.id);
    S.project = await api(`/api/projects/${S.project.id}/cards`, { json: { shot_id: id } });
    const newCards = S.project.items.filter(i => i.origin === "card");
    S.selection = S.selection.map(s => { const k = oldCards.indexOf(s); return k >= 0 && newCards[k] ? newCards[k].id : s; });
    saveSel(); renderProject(); toast("Grafiken neu erstellt"); announce("Grafiken neu erstellt");
    $(`[data-card="${id}"]`)?.focus();
  } catch (e) { toast(e.message); busy(btn, false); }
}
async function delItem(id) {
  const i = S.project.items.find(x => x.id === id);
  if (!confirm(`„${i?.label}“ löschen?`)) return;
  await api(`/api/projects/${S.project.id}/items/${id}`, { method: "DELETE" });
  S.project.items = S.project.items.filter(i => i.id !== id);
  S.selection = S.selection.filter(s => s !== id); saveSel(); renderProject(); announce("Gelöscht");
}

// ============================================================ 4. Upload + Auswahl
const drop = $("#drop");
["dragenter", "dragover"].forEach(ev => drop.addEventListener(ev, e => { e.preventDefault(); drop.classList.add("over"); }));
["dragleave", "drop"].forEach(ev => drop.addEventListener(ev, e => { e.preventDefault(); drop.classList.remove("over"); }));
drop.addEventListener("drop", e => uploadFiles(e.dataTransfer.files));
$("#btnPickFiles").onclick = () => $("#fileInput").click();
$("#fileInput").addEventListener("change", e => { uploadFiles(e.target.files); e.target.value = ""; });
async function uploadFiles(files) {
  if (!files.length || !S.project) return;
  const fd = new FormData(); [...files].forEach(f => fd.append("files", f));
  toast(`Lade ${files.length} Datei(en) hoch …`, 60000); announce(`Lade ${files.length} Dateien hoch`);
  try {
    const d = await api(`/api/projects/${S.project.id}/upload`, { method: "POST", body: fd });
    S.project.items.push(...d.added); S.selection.push(...d.added.map(i => i.id)); saveSel();
    renderProject(); const m = d.errors.length ? d.errors.join(" · ") : `${d.added.length} hinzugefügt und ausgewählt`; toast(m); announce(m);
  } catch (e) { toast(e.message); }
}
function renderSelection() {
  const it = S.selection.map(id => S.project.items.find(i => i.id === id)).filter(Boolean);
  $("#selCount").textContent = `(${it.length} ausgewählt)`;
  $("#selection").innerHTML = it.map((i, k) => `<li data-id="${i.id}">
    <span class="n" aria-hidden="true">${k + 1}</span>
    <img src="${i.kind === "video" ? (i.thumb ? fileUrl(i.thumb) : "") : fileUrl(i.thumb || i.file)}" alt="">
    <div><div class="lbl" id="sl-${i.id}">${k + 1}. ${esc(i.label)} ${i.kind === "video" ? "(Video)" : ""}</div>
      <label class="sr-only" for="alt-${i.id}">Bildbeschreibung für ${esc(i.label)}</label>
      <input id="alt-${i.id}" class="alt" placeholder="Bildbeschreibung (Alt-Text), z. B. „Startseite von ${esc(S.project.repo.name)} auf dem Handy“" value="${esc(i.alt || "")}"></div>
    <div class="btns" role="group" aria-labelledby="sl-${i.id}">
      <button type="button" class="small" data-mv="-1" aria-label="Nach oben" ${k === 0 ? "disabled" : ""}>↑</button>
      <button type="button" class="small" data-mv="1" aria-label="Nach unten" ${k === it.length - 1 ? "disabled" : ""}>↓</button>
      <button type="button" class="small" data-rm aria-label="Aus Auswahl entfernen">✕</button></div></li>`).join("")
    || `<li class="muted">Noch nichts ausgewählt. Wähle oben mit dem runden Knopf ein Bild aus.</li>`;
  $$("#selection li[data-id]").forEach(li => {
    const id = li.dataset.id;
    $(".alt", li).oninput = e => { S.project.items.find(i => i.id === id).alt = e.target.value; };
    $$("[data-mv]", li).forEach(b => b.onclick = () => { const k = S.selection.indexOf(id), t = k + +b.dataset.mv;
      if (t < 0 || t >= S.selection.length) return; [S.selection[k], S.selection[t]] = [S.selection[t], S.selection[k]]; saveSel(); renderGrids(); renderSelection();
      announce(`Jetzt an Position ${t + 1}`); const nb = $(`#selection li[data-id="${id}"] [data-mv="${b.dataset.mv}"]`); (nb && !nb.disabled ? nb : $(`#selection li[data-id="${id}"] [data-rm]`)).focus(); });
    $("[data-rm]", li).onclick = () => { toggleSel(id); ($("#selection button") || $("#h4")).focus(); };
  });
}

// ============================================================ 5. Link & Texte
function renderLink() {
  const p = S.project, opts = [["repo", `GitHub-Repo · ${p.repo.url}`, p.repo.url]];
  (p.sources || []).filter(s => s.url).forEach(s => opts.push([s.url, `${s.label || s.url}`, s.url]));
  if (p.repo.homepage) opts.push([p.repo.homepage, `Homepage · ${p.repo.homepage}`, p.repo.homepage]);
  opts.push(["custom", "Eigener Link …", ""]);
  const seen = new Set();
  $("#linkTarget").innerHTML = opts.filter(o => !seen.has(o[2] || o[0]) && seen.add(o[2] || o[0]))
    .map(([v, l, u]) => `<option value="${esc(u || v)}" ${(u || v) === p.link ? "selected" : ""}>${esc(l)}</option>`).join("");
  $("#shortLink").textContent = p.short ? `${p.short}  (${p.short_service || ""})` : "–";
  $("#textLang").value = ["de", "en"].includes(p.lang) ? p.lang : "en";
}
$("#linkTarget").addEventListener("change", e => { const custom = e.target.value === "custom" || e.target.value === "";
  show("#customLinkWrap", custom); if (custom) $("#customLink").focus(); else setLink(e.target.value); });
$("#customLink").addEventListener("change", e => e.target.value.startsWith("http") && setLink(e.target.value));
async function setLink(url) {
  $("#shortLink").textContent = "kürze …";
  try { S.project = await api(`/api/projects/${S.project.id}/link`, { json: { url } }); renderLink(); renderTexts(); toast("Link aktualisiert – Texte angepasst"); announce(`Neuer Kurzlink ${S.project.short}`); }
  catch (e) { toast(e.message); }
}
async function regenTexts(ai, btn) {
  busy(btn, true, ai ? "KI schreibt …" : "…");
  try { S.project = await api(`/api/projects/${S.project.id}/texts`, { json: { lang: $("#textLang").value, ai } }); renderTexts(); announce("Texte erstellt"); }
  catch (e) { toast(e.message); } finally { busy(btn, false); }
}
$("#btnTemplate").onclick = e => regenTexts(false, e.currentTarget);
$("#btnAI").onclick = e => regenTexts(true, e.currentTarget);
function renderTexts() {
  const plats = S.meta.platforms.filter(p => S.enabled.has(p.id));
  $("#texts").innerHTML = plats.map(p => `<div class="tbox"><div class="head"><label for="tx-${p.id}"><b>${esc(p.name)}</b></label>
      <span class="cnt" id="cnt-${p.id}" data-p="${p.id}"></span></div>
    <textarea id="tx-${p.id}" data-p="${p.id}" aria-describedby="cnt-${p.id}">${esc(S.project.texts[p.id] || "")}</textarea></div>`).join("")
    || `<p class="muted">Wähle unten in Schritt 6 mindestens eine Plattform aus.</p>`;
  $$("#texts textarea").forEach(t => { t.oninput = () => { S.project.texts[t.dataset.p] = t.value; count(t); }; count(t); });
}
function count(t) {
  const p = S.meta.platforms.find(x => x.id === t.dataset.p);
  let n = [...t.value].length;
  if (p.id === "x") n = [...t.value.replace(/https?:\/\/\S+/g, "x".repeat(23))].length;
  const c = $(`#cnt-${p.id}`), over = n > p.text_limit;
  c.textContent = `${n} / ${p.text_limit} Zeichen${over ? " – zu lang!" : ""}`; c.classList.toggle("over", over);
  t.setAttribute("aria-invalid", over);
}

// ============================================================ 6. Plattformen
function preview(p) {
  const it = S.selection.map(id => S.project.items.find(i => i.id === id)).filter(Boolean).filter(i => i.format !== "story");
  const imgs = it.filter(i => i.kind === "image").length, vids = it.filter(i => i.kind === "video").length;
  let use, warn = "";
  if (p.mix) { use = Math.min(it.length, Math.max(p.max_images, p.max_videos)); if (it.length > use) warn = `nur die ersten ${use} Medien`; }
  else if (vids && (!imgs || it[0].kind === "video")) { use = `1 Video`; if (imgs) warn = "Bilder werden weggelassen (nicht mit Video kombinierbar)"; }
  else { use = Math.min(imgs, p.max_images); if (vids) warn = "Videos werden weggelassen"; else if (imgs > p.max_images) warn = `nur die ersten ${p.max_images} Bilder`; }
  if (p.needs_media && !it.length) warn = "braucht mindestens ein Bild";
  return { text: typeof use === "number" ? `${use} Medien` : use, warn };
}
function platCard(p) {
  const on = S.enabled.has(p.id) && p.configured, pv = preview(p);
  return `<li class="plat ${on ? "on" : ""} ${p.configured ? "" : "off"}">
    <label><input type="checkbox" data-p="${p.id}" ${on ? "checked" : ""} ${p.configured ? "" : "disabled"} aria-describedby="pi-${p.id}">
      <span class="pname">${esc(p.name)}</span>${p.configured ? "" : '<span class="badge">nicht eingerichtet</span>'}</label>
    <div class="info" id="pi-${p.id}">${esc(p.openness)}${p.configured ? ` · ${pv.text}, max. ${p.text_limit} Zeichen` : ""}</div>
    ${p.configured && pv.warn ? `<div class="warn">⚠ ${esc(pv.warn)}</div>` : ""}
    ${p.configured ? "" : `<button type="button" class="small" data-setup="${p.id}">${esc(p.name)} einrichten</button>`}
    <div class="info">${esc(p.note)}</div></li>`;
}
function renderPlatforms() {
  $("#plats").innerHTML = S.meta.platforms.filter(p => !p.manual).map(platCard).join("");
  $("#platsManual").innerHTML = S.meta.platforms.filter(p => p.manual).map(platCard).join("");
  if (S.meta.platforms.some(p => p.manual && S.enabled.has(p.id))) $("#manualBox").open = true;
  $$("#plats input[type=checkbox], #platsManual input[type=checkbox]").forEach(cb => cb.onchange = () => {
    cb.checked ? S.enabled.add(cb.dataset.p) : S.enabled.delete(cb.dataset.p); LS.set("enabled", [...S.enabled]); renderPlatforms(); renderTexts();
    $(`[data-p="${cb.dataset.p}"][type=checkbox]`).focus(); });
  $$("[data-setup]").forEach(b => b.onclick = () => openSettings(b.dataset.setup));
  $("#igStory").parentElement.classList.toggle("hidden", !S.enabled.has("instagram"));
}
async function doPublish(dry) {
  const plats = [...S.enabled].filter(id => S.meta.platforms.find(p => p.id === id)?.configured);
  if (!plats.length) return toast("Keine eingerichtete Plattform ausgewählt.");
  for (const id of plats) {
    const p = S.meta.platforms.find(x => x.id === id), t = S.project.texts[id] || "";
    if ([...t].length > p.text_limit && id !== "x") { toast(`${p.name}: Text ist zu lang.`); $(`#tx-${id}`)?.focus(); return; }
  }
  const auto = plats.filter(id => !S.meta.platforms.find(p => p.id === id).manual);
  const names = auto.map(id => S.meta.platforms.find(p => p.id === id).name).join(", ");
  if (!dry && auto.length && !confirm(`Jetzt wirklich veröffentlichen auf:\n\n${names}?\n\n(Plattformen „von Hand“ bekommen nur ein Paket zum Herunterladen.)`)) return;
  const items = S.selection.map(id => ({ id, alt: S.project.items.find(i => i.id === id)?.alt || "" }));
  const story = $("#igStory").checked ? S.project.items.filter(i => i.format === "story").map(i => i.id) : [];
  const btn = dry ? $("#btnDry") : $("#btnPublish"); busy(btn, true, dry ? "prüfe …" : "veröffentliche …");
  announce(dry ? "Testlauf läuft" : "Veröffentlichung läuft");
  try {
    await api(`/api/projects/${S.project.id}/publish`, { json: { platforms: plats, texts: S.project.texts, items, story_items: story, dry_run: dry } });
    S.project = await api(`/api/projects/${S.project.id}`); followJob();
    const wait = () => { if (S.project.job?.status === "running") return setTimeout(wait, 800); busy(btn, false); renderResults();
      const r = Object.values(S.project.results || {}); announce(`${dry ? "Testlauf" : "Veröffentlichung"} fertig: ${r.filter(x => x.ok).length} erfolgreich, ${r.filter(x => !x.ok).length} fehlgeschlagen.`); };
    wait();
  } catch (e) { toast(e.message); busy(btn, false); }
}
$("#btnDry").onclick = () => doPublish(true);
$("#btnPublish").onclick = () => doPublish(false);
function renderPublishLog() { $("#pubLog").innerHTML = (S.project.job?.log || []).map(l => `<li>${esc(l)}</li>`).join(""); }
function renderResults() {
  const r = S.project.results || {};
  $("#results").innerHTML = Object.entries(r).map(([id, v]) => {
    const p = S.meta.platforms.find(x => x.id === id);
    if (v.manual) return `<div class="res ok"><b>📦 ${esc(p?.name || id)}</b> – von Hand hochladen:
      <p class="small">${esc(v.howto || "")}</p>
      <div class="row wrap"><button type="button" class="small" data-mzip="${id}">⬇ Paket herunterladen</button>
        <button type="button" class="small" data-mcopy="${id}">📋 Text kopieren</button>
        <a class="btnlike small" href="${esc(v.url)}" target="_blank" rel="noopener">↗ ${esc(p?.name || id)} öffnen<span class="sr-only"> (neuer Tab)</span></a></div></div>`;
    return `<div class="res ${v.ok ? "ok" : "fail"}"><span aria-hidden="true">${v.ok ? "✅" : "❌"}</span> <b>${esc(p?.name || id)}</b>: ${v.ok ? "" : "Fehler – "}${esc(v.message)}
      ${v.url ? ` – <a href="${esc(v.url)}" target="_blank" rel="noopener">Beitrag ansehen<span class="sr-only"> auf ${esc(p?.name)} (öffnet neuen Tab)</span> ↗</a>` : ""}
      ${v.urls?.length > 1 ? `<div class="small">${v.urls.map(u => `<a href="${esc(u)}" target="_blank" rel="noopener">${esc(u)}</a>`).join("<br>")}</div>` : ""}
      ${v.manual_text ? `<div class="row"><button type="button" class="small" data-mcopy="${id}">📋 Text für die App kopieren</button></div>` : ""}</div>`;
  }).join("");
  $$("[data-mzip]").forEach(b => b.onclick = () => downloadZip(r[b.dataset.mzip].items, b.dataset.mzip, b));
  $$("[data-mcopy]").forEach(b => b.onclick = () => copyText(S.project.texts[b.dataset.mcopy] || "", b));
}
async function copyText(t, btn) {
  try { await navigator.clipboard.writeText(t); }
  catch { const ta = Object.assign(document.createElement("textarea"), { value: t }); document.body.append(ta); ta.select(); document.execCommand("copy"); ta.remove(); }
  toast("Text kopiert"); announce("Text in die Zwischenablage kopiert"); if (btn) { const o = btn.textContent; btn.textContent = "✓ kopiert"; setTimeout(() => btn.textContent = o, 1500); }
}
async function downloadZip(items, platform, btn) {
  busy(btn, true, "packe …");
  try {
    const r = await fetch(`/api/projects/${S.project.id}/export`, { method: "POST", headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ items: items ?? S.selection, texts: S.project.texts, platform }) });
    if (!r.ok) throw new Error((await r.json().catch(() => ({}))).error || "Export fehlgeschlagen");
    const name = (r.headers.get("Content-Disposition") || "").match(/filename="([^"]+)"/)?.[1] || "export.zip";
    const url = URL.createObjectURL(await r.blob());
    Object.assign(document.createElement("a"), { href: url, download: name }).click();
    setTimeout(() => URL.revokeObjectURL(url), 5000); announce("Download gestartet");
  } catch (e) { toast(e.message); } finally { busy(btn, false); }
}
$("#btnZip").onclick = e => downloadZip(null, null, e.currentTarget);

// ============================================================ Konten & Dienste
const GROUPS = { github: "GitHub", mastodon: "Mastodon (+ GoToSocial, Akkoma …)", bluesky: "Bluesky", lemmy: "Lemmy", peertube: "PeerTube (Video)", pixelfed: "Pixelfed",
  misskey: "Misskey / Sharkey", threads: "Threads", instagram: "Instagram", linkedin: "LinkedIn", tiktok: "TikTok (Entwurf in die App)",
  telegram: "Telegram", discord: "Discord", x: "X / Twitter (unter Vorbehalt, kostenpflichtig)",
  hosting: "Bild-Hosting (für Threads & Instagram)", shortlink: "Link-Kürzer", ai: "KI für Texte (optional)", feedback: "Feedback-Kanal" };
function openSettings(focus) {
  const s = S.meta.settings, plat = id => S.meta.platforms.find(p => p.id === id);
  $("#settingsBody").innerHTML = Object.entries(GROUPS).map(([g, title]) => {
    const fields = s[g] || [], set = fields.filter(f => f.is_set).length;
    const status = plat(g) ? (plat(g).configured ? '<span class="badge good">eingerichtet</span>' : '<span class="badge">nicht eingerichtet</span>')
                           : (set ? `<span class="badge good">${set}/${fields.length}</span>` : "");
    return `<details class="sgroup" ${focus === g ? "open" : ""} data-g="${g}"><summary>${esc(title)} ${status}</summary>
      ${fields.map(f => `<div class="f"><label for="cfg-${f.key}">${esc(f.label)}</label>
        <input id="cfg-${f.key}" name="${f.key}" type="${f.secret ? "password" : "text"}" value="${esc(f.value)}" placeholder="${f.secret && f.is_set ? "•••••• gespeichert" : ""}"
          autocomplete="off" ${f.hint ? `aria-describedby="h-${f.key}"` : ""}>
        ${f.hint ? `<div class="h" id="h-${f.key}">${esc(f.hint)}</div>` : ""}${f.from_env ? `<div class="h">⚠ wird durch Umgebungsvariable überschrieben</div>` : ""}</div>`).join("")}
      ${plat(g)?.oauth ? `<p><a class="btnlike small" href="/oauth/${g}/start" data-oauth="${g}">🔗 Mit ${esc(plat(g).name)} verbinden</a>
        <span class="small muted">Erst Client-ID und Secret speichern, dann verbinden. Du wirst zur Anmeldeseite weitergeleitet.</span></p>` : ""}
      ${plat(g) && !plat(g).oauth ? `<button type="button" class="small" data-test="${g}">Verbindung testen</button> <span class="small" data-tres="${g}" role="status"></span>` : ""}
    </details>`;
  }).join("");
  $$("[data-test]").forEach(b => b.onclick = async () => {
    await saveSettings(); busy(b, true, "teste …");
    const r = await api(`/api/platforms/${b.dataset.test}/test`, { method: "POST" }).catch(e => ({ ok: false, message: e.message }));
    $(`[data-tres="${b.dataset.test}"]`).innerHTML = `<span class="badge ${r.ok ? "good" : "bad"}">${esc(r.message)}</span>`; busy(b, false);
  });
  $$("[data-oauth]").forEach(a => a.onclick = async e => { e.preventDefault(); await saveSettings(); location.href = a.href; });
  $("#dlgSettings").showModal();
  if (focus) { const d = $(`[data-g="${focus}"]`); d?.scrollIntoView({ block: "start" }); $("input", d)?.focus(); }
}
async function saveSettings() {
  const values = {}; $$("#settingsBody input").forEach(i => values[i.name] = i.value);
  S.meta = await api("/api/settings", { json: values });
  S.meta.platforms.filter(p => p.configured && !S.enabled.has(p.id) && !LS.get("enabled", []).includes(p.id)).forEach(p => S.enabled.add(p.id));
  LS.set("enabled", [...S.enabled]); updateAI();
  if (S.project) { renderPlatforms(); renderTexts(); }
}
$("#btnSettings").onclick = () => openSettings();
$("#btnSaveSettings").onclick = async e => { e.preventDefault(); await saveSettings(); toast("Gespeichert"); announce("Gespeichert"); $("#dlgSettings").close(); };

$("#btnProjects").onclick = async () => {
  const list = await api("/api/projects");
  $("#projectList").innerHTML = list.map(p => `<li><span><b>${esc(p.repo)}</b> <span class="muted small">${new Date(p.created * 1000).toLocaleString("de-DE")}</span>
    ${p.posted ? '<span class="badge good">gepostet</span>' : ""}</span><span><button type="button" class="small" data-open="${p.id}">öffnen</button>
    <button type="button" class="small" data-pdel="${p.id}" aria-label="Projekt ${esc(p.repo)} löschen">🗑</button></span></li>`).join("")
    || "<li class='muted'>Noch keine Projekte.</li>";
  $$("[data-open]").forEach(b => b.onclick = () => { location.hash = b.dataset.open; $("#dlgProjects").close(); S.announcedDone = true; loadProject(b.dataset.open).then(() => focusStep(3)); });
  $$("[data-pdel]").forEach(b => b.onclick = async () => { if (!confirm("Projekt löschen?")) return; await api(`/api/projects/${b.dataset.pdel}`, { method: "DELETE" }); b.closest("li").remove(); });
  $("#dlgProjects").showModal();
};
$("#btnDeleteAll").onclick = async () => {
  if (!confirm("Wirklich ALLE Projekte, Screenshots, hochgeladenen Fotos/Videos und Webseiten löschen?\n\nDeine Zugangsdaten bleiben erhalten.")) return;
  const d = await api("/api/projects", { method: "DELETE" }); toast(`${d.deleted} Ordner gelöscht`); announce("Alle Daten gelöscht");
  $("#dlgProjects").close(); location.hash = ""; location.reload();
};

