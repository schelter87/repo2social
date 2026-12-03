// repo2social · Freier Beitrag (ohne GitHub) + Feedback · MIT · (c) 2026 schelter87

// ============================================================ Modus: GitHub oder frei
function setMode(mode) {
  LS.set("mode", mode);
  $$("input[name=mode]").forEach(r => r.checked = r.value === mode);
  const free = mode === "free";
  show("#ghBox", !free); show("#freeBox", free);
  if (free) { $("#scanResult").innerHTML = ""; renderFree(); }
  else { $("#freeBox").innerHTML = ""; }
}
$$("input[name=mode]").forEach(r => r.onchange = () => { setMode(r.value); announce(r.value === "free" ? "Freier Beitrag ohne GitHub" : "GitHub-Projekt"); });

function renderFree() {
  const m = LS.get("freeMeta", {});
  S.queue = []; S.site = null;
  $("#freeBox").innerHTML = `
  <form id="freeForm" novalidate>
    <div class="dgrid">
      <div class="field"><label for="fTitle"><b>Titel *</b></label><input id="fTitle" required value="${esc(m.title || "")}" placeholder="z. B. Mein Konzert am Samstag"></div>
      <div class="field"><label for="fBy"><b>Von / Name (optional)</b></label><input id="fBy" value="${esc(m.byline || "")}" placeholder="z. B. Band XY oder dein Name"></div>
      <div class="field full"><label for="fDesc"><b>Beschreibung</b></label><textarea id="fDesc" rows="3" placeholder="Worum geht es? 1–3 Sätze.">${esc(m.description || "")}</textarea></div>
      <div class="field"><label for="fLink"><b>Link (optional)</b></label><input id="fLink" inputmode="url" value="${esc(m.link || "")}" placeholder="https://…"></div>
      <div class="field"><label for="fTags"><b>Hashtags (optional)</b></label><input id="fTags" value="${esc(m.tags || "")}" placeholder="musik, live, berlin"></div>
      <div class="field"><label for="fLang"><b>Sprache der Texte</b></label><select id="fLang">
        <option value="de" ${m.lang !== "en" ? "selected" : ""}>Deutsch</option><option value="en" ${m.lang === "en" ? "selected" : ""}>Englisch</option></select></div>
    </div>
    <fieldset class="srcpick"><legend>Webseite fotografieren (optional)</legend>
      <div style="padding:12px 16px">
        <div class="row wrap"><div class="field grow"><label for="fUrl">Öffentliche Adresse</label><input id="fUrl" inputmode="url" placeholder="https://…"></div>
          <button type="button" id="fUrlAdd">+ Hinzufügen</button></div>
        <p class="hint">Oder eine eigene Webseite hochladen, die (noch) nicht online ist. Sie bleibt auf deinem Rechner:</p>
        <div class="row wrap">
          <button type="button" id="fZipBtn">📦 ZIP- oder HTML-Dateien wählen …</button>
          <button type="button" id="fDirBtn">📁 Ganzen Ordner wählen …</button>
          <input type="file" id="fZip" multiple accept=".zip,.html,.htm,.css,.js,.png,.jpg,.jpeg,.gif,.svg,.webp,.woff,.woff2,.json" class="sr-only" tabindex="-1" aria-hidden="true">
          <input type="file" id="fDir" webkitdirectory multiple class="sr-only" tabindex="-1" aria-hidden="true">
        </div>
        <div id="fSite" aria-live="polite"></div>
      </div>
    </fieldset>
    <h3 id="qh">Diese Seiten werden fotografiert <span class="muted small" id="qcount"></span></h3>
    <ul class="queue" id="queue" aria-labelledby="qh"></ul>
    <p class="hint">Keine Webseite? Kein Problem – lass die Liste leer. Eigene Fotos und Videos fügst du im nächsten Schritt hinzu.</p>
    <div class="row"><button type="submit" class="primary big" id="fStart">Weiter →</button></div>
  </form>`;
  renderQueue();
  const save = () => LS.set("freeMeta", { title: $("#fTitle").value, byline: $("#fBy").value, description: $("#fDesc").value,
    link: $("#fLink").value, tags: $("#fTags").value, lang: $("#fLang").value });
  $$("#freeForm input, #freeForm textarea, #freeForm select").forEach(el => el.addEventListener("change", save));
  const addUrl = () => { const u = $("#fUrl").value.trim(); if (!/^https?:\/\//.test(u)) { toast("Bitte eine Adresse mit https:// eingeben."); $("#fUrl").focus(); return; }
    addSrc({ key: "url:" + u, mode: "url", url: u, label: u }); $("#fUrl").value = ""; $("#fUrl").focus(); };
  $("#fUrlAdd").onclick = addUrl;
  $("#fUrl").onkeydown = e => { if (e.key === "Enter") { e.preventDefault(); addUrl(); } };
  $("#fZipBtn").onclick = () => $("#fZip").click();
  $("#fDirBtn").onclick = () => $("#fDir").click();
  $("#fZip").onchange = e => uploadSite(e.target.files);
  $("#fDir").onchange = e => uploadSite(e.target.files);
  $("#freeForm").onsubmit = e => { e.preventDefault(); save(); startFree(); };
}

async function uploadSite(files) {
  if (!files.length) return;
  const fd = new FormData();
  [...files].forEach(f => fd.append("files", f, f.webkitRelativePath || f.name));
  $("#fSite").innerHTML = `<p>Lade ${files.length} Datei(en) hoch …</p>`;
  try {
    const d = await api("/api/sites", { method: "POST", body: fd });
    S.site = d;
    if (!d.files.length) { $("#fSite").innerHTML = `<p class="badge bad" role="alert">Keine HTML-Datei gefunden.</p>`; return; }
    $("#fSite").innerHTML = `<p>${d.count} Dateien hochgeladen, ${d.files.length} Seite(n) gefunden:</p>
      <ul class="srcrows">${d.files.slice(0, 50).map((f, i) => `<li><span class="grow"><code>${esc(f.path)}</code> ${langBadge(f.lang, f.lang_label)}<br>
        <span class="muted small">${esc(f.title || "")}</span></span>${addBtn(f.path, `data-sf="${i}"`)}</li>`).join("")}</ul>`;
    $$("[data-sf]").forEach(b => b.onclick = () => { const f = d.files[+b.dataset.sf];
      addSrc({ key: `site:${d.site_id}:${f.path}`, mode: "site", site_id: d.site_id, path: f.path, label: `${f.path} (hochgeladen)` }); });
    const f0 = d.files[0]; addSrc({ key: `site:${d.site_id}:${f0.path}`, mode: "site", site_id: d.site_id, path: f0.path, label: `${f0.path} (hochgeladen)` });
  } catch (e) { $("#fSite").innerHTML = `<p class="badge bad" role="alert">${esc(e.message)}</p>`; }
}

async function startFree() {
  const title = $("#fTitle").value.trim();
  if (!title) { $("#fTitle").setAttribute("aria-invalid", "true"); toast("Bitte einen Titel eingeben."); $("#fTitle").focus(); return; }
  $("#fTitle").removeAttribute("aria-invalid");
  const btn = $("#fStart"); busy(btn, true, "Starte …");
  try {
    const meta = { title, byline: $("#fBy").value, description: $("#fDesc").value, link: $("#fLink").value, tags: $("#fTags").value, lang: $("#fLang").value };
    const sources = S.queue.map(({ mode, path, url, label, site_id }) => ({ mode, path, url, label, site_id }));
    const { id } = await api("/api/projects", { json: { kind: "free", meta, sources } });
    location.hash = id; S.selection = []; S.announcedDone = false;
    await loadProject(id); focusStep(2);
  } catch (e) { toast(e.message); } finally { busy(btn, false); }
}

// ============================================================ Feedback
function fbBody() {
  const type = $("#fbType").selectedOptions[0].textContent, text = $("#fbText").value.trim();
  let b = `**Art:** ${type}\n\n${text || "_(keine Beschreibung)_"}\n`;
  if ($("#fbSys").checked) {
    const de = JSON.parse(localStorage.getItem("r2s-display") || "{}");
    b += `\n---\n<details><summary>Technische Infos</summary>\n\n` +
      `- repo2social: ${S.meta?.version || "?"}\n- Browser: ${navigator.userAgent}\n- Bildschirm: ${screen.width}×${screen.height}, Fenster ${innerWidth}×${innerHeight}\n` +
      `- Anzeige: Thema ${document.documentElement.dataset.theme}, Zoom ${Math.round((de.zoom || 1) * 100)} %, Schrift ${de.font || "system"}\n` +
      `- FFmpeg: ${S.meta?.ffmpeg ? "ja" : "nein"}\n- Eingerichtete Plattformen: ${(S.meta?.platforms || []).filter(p => p.configured && !p.manual).map(p => p.id).join(", ") || "keine"}\n` +
      `- Projektart: ${S.project ? (S.project.kind || "github") : "–"}\n\n</details>\n`;
  }
  return b;
}
const fbLabels = { bug: "bug", idea: "enhancement", a11y: "accessibility", question: "question", praise: "feedback" };
function fbUpdate() {
  $("#fbPreview").textContent = `${$("#fbTitle").value}\n\n${fbBody()}`;
  const fb = S.meta?.feedback || {};
  $("#fbGitHub").disabled = !fb.repo;
  $("#fbGitHub").title = fb.repo ? `Öffnet github.com/${fb.repo}/issues/new` : "Kein Feedback-Repo eingetragen (🔑 Konten → Feedback-Kanal)";
  $("#fbMail").classList.toggle("hidden", !fb.email);
}
$("#btnFeedback").onclick = () => { fbUpdate(); $("#dlgFeedback").showModal(); $("#fbType").focus(); };
["fbType", "fbTitle", "fbText", "fbSys"].forEach(id => $("#" + id).addEventListener("input", fbUpdate));
$("#fbCopy").onclick = e => copyText(`${$("#fbTitle").value}\n\n${fbBody()}`, e.currentTarget);
$("#fbGitHub").onclick = () => {
  const title = $("#fbTitle").value.trim(); if (!title) { toast("Bitte einen kurzen Titel eingeben."); $("#fbTitle").focus(); return; }
  const body = fbBody().slice(0, 6000);
  const u = `https://github.com/${S.meta.feedback.repo}/issues/new?` + new URLSearchParams({ title, body, labels: fbLabels[$("#fbType").value] });
  window.open(u, "_blank", "noopener"); announce("GitHub wurde in einem neuen Tab geöffnet");
};
$("#fbMail").onclick = () => {
  const title = $("#fbTitle").value.trim() || "Feedback zu repo2social";
  location.href = `mailto:${S.meta.feedback.email}?` + new URLSearchParams({ subject: `[repo2social] ${title}`, body: fbBody() }).toString().replace(/\+/g, "%20");
};

// ============================================================ Start
(async () => { await init(); setMode(LS.get("mode", "github")); })();
