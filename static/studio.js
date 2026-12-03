// repo2social · Studio: Text auf Bilder & Kurzvideos · MIT · (c) 2026 schelter87
const ST = { data: null, built: null };
const stKey = () => "studio-" + S.project.id;
const SAFE_ZONES = { "9:16": [230, 330], "4:5": [70, 70], "1:1": [70, 70], "16:9": [60, 60] };
const FMT_SIZE = { "9:16": [1080, 1920], "4:5": [1080, 1350], "1:1": [1080, 1080], "16:9": [1920, 1080] };
const FONT_CSS = { system: "system-ui, sans-serif", atkinson: "'Atkinson Hyperlegible', sans-serif", lexend: "Lexend, sans-serif",
  opendyslexic: "OpenDyslexic, sans-serif", serif: "Georgia, serif", impact: "Impact, 'Arial Black', sans-serif" };
const FONT_LABEL = { system: "Systemschrift", atkinson: "Atkinson Hyperlegible", lexend: "Lexend", opendyslexic: "OpenDyslexic", serif: "Georgia (Serifen)", impact: "Impact (fett)" };

function stDefaults() {
  const p = S.project, link = (p.short || p.link || "").replace(/^https?:\/\//, "");
  return { fmt: "9:16", fit: "blur", style: { font: "atkinson", size: 64, color: "#ffffff", box: "#000000", box_opacity: 0.55, bold: true, align: "center" },
    slides: [], outro: { on: true, title: p.repo.name, text: link ? `🔗 ${link} · Link in Bio` : "Danke fürs Zuschauen!", duration: 3 },
    music: null, music_name: "", music_volume: 0.35, keep_audio: true, zoom: true, preview: 0 };
}
const stSave = () => LS.set(stKey(), ST.data);
const itemOf = id => S.project.items.find(i => i.id === id);
function takeSelection() {
  ST.data.slides = S.selection.map(itemOf).filter(Boolean).map(i => ({ id: i.id, text: "", pos: "bottom", duration: i.kind === "video" ? Math.min(Math.round(i.duration || 10), 60) : 3 }));
  ST.data.preview = 0; stSave();
}

function renderStudio() {
  if (!S.project) return;
  if (ST.built !== S.project.id) {
    ST.data = Object.assign(stDefaults(), LS.get(stKey(), {}));
    if (!ST.data.slides.length) takeSelection();
    buildStudio(); ST.built = S.project.id;
  }
  ST.data.slides = ST.data.slides.filter(s => itemOf(s.id));
  renderSlides(); renderPreview();
}

function buildStudio() {
  const d = ST.data, f = S.meta.studio;
  $("#studio").innerHTML = `
  <div class="stgrid">
    <div>
      <div class="dgrid">
        <div class="field"><label for="stFmt"><b>Format</b></label><select id="stFmt">
          ${Object.entries(f.formats).map(([k, l]) => `<option value="${k}" ${d.fmt === k ? "selected" : ""}>${esc(l)}</option>`).join("")}</select></div>
        <div class="field"><label for="stFit"><b>Bild einpassen</b></label><select id="stFit">
          <option value="blur" ${d.fit === "blur" ? "selected" : ""}>ganzes Bild, unscharfer Hintergrund</option>
          <option value="cover" ${d.fit === "cover" ? "selected" : ""}>formatfüllend zuschneiden</option></select></div>
        <div class="field"><label for="stFont"><b>Schrift</b></label><select id="stFont">
          ${f.fonts.map(k => `<option value="${k}" ${d.style.font === k ? "selected" : ""} style="font-family:${FONT_CSS[k]}">${FONT_LABEL[k] || k}</option>`).join("")}</select></div>
        <div class="field"><label for="stAlign"><b>Ausrichtung</b></label><select id="stAlign">
          ${[["center", "mittig"], ["left", "links"], ["right", "rechts"]].map(([v, l]) => `<option value="${v}" ${d.style.align === v ? "selected" : ""}>${l}</option>`).join("")}</select></div>
        <div class="rng"><label for="stSize">Textgröße</label><input id="stSize" type="range" min="32" max="140" step="2" value="${d.style.size}"><output>${d.style.size}</output></div>
        <div class="rng"><label for="stOp">Deckkraft des Textkastens</label><input id="stOp" type="range" min="0" max="1" step="0.05" value="${d.style.box_opacity}"><output>${Math.round(d.style.box_opacity * 100)} %</output></div>
        <div class="field"><label for="stColor"><b>Textfarbe</b></label><input id="stColor" type="color" value="${d.style.color}"></div>
        <div class="field"><label for="stBox"><b>Kastenfarbe</b></label><input id="stBox" type="color" value="${d.style.box}"></div>
        <label class="check full"><input type="checkbox" id="stBold" ${d.style.bold ? "checked" : ""}> Fett</label>
      </div>
      <p class="small" id="stContrast" aria-live="polite"></p>
    </div>
    <figure class="stpv-wrap"><div class="stpv" id="stPv" aria-hidden="true"></div>
      <figcaption class="small muted" id="stPvCap"></figcaption></figure>
  </div>

  <h3 id="hSlides">Folien <span class="muted small" id="stCount"></span></h3>
  <div class="row wrap"><button type="button" id="stTake">Aktuelle Auswahl übernehmen</button>
    <span class="hint" style="margin:0">Reihenfolge, Text, Position und Dauer stellst du je Folie ein. Leerer Text = keine Schrift auf dieser Folie.</span></div>
  <ol id="stSlides" class="selection stslides" aria-labelledby="hSlides"></ol>

  <details class="sgroup" open><summary>Video-Einstellungen</summary>
    <div class="dgrid">
      <label class="check full"><input type="checkbox" id="stOutro" ${d.outro.on ? "checked" : ""}> Abschlussbild mit Link anhängen</label>
      <div class="field"><label for="stOTitle"><b>Abschluss: Überschrift</b></label><input id="stOTitle" value="${esc(d.outro.title)}"></div>
      <div class="field"><label for="stOText"><b>Abschluss: Text</b></label><input id="stOText" value="${esc(d.outro.text)}"></div>
      <div class="field"><label for="stODur"><b>Abschluss: Sekunden</b></label><input id="stODur" type="number" min="1" max="10" step="0.5" value="${d.outro.duration}"></div>
      <label class="check"><input type="checkbox" id="stZoom" ${d.zoom ? "checked" : ""}> Leichter Zoom bei Bildern</label>
      <label class="check"><input type="checkbox" id="stKeep" ${d.keep_audio ? "checked" : ""}> Originalton der Videos behalten</label>
      <div class="field full"><span><b>Musik (optional)</b></span>
        <div class="row wrap" style="margin:0"><button type="button" id="stMusicBtn">🎵 Audiodatei wählen …</button>
          <input type="file" id="stMusic" accept="audio/*,.mp3,.m4a,.wav,.ogg,.flac" class="sr-only" tabindex="-1" aria-hidden="true">
          <span id="stMusicName" class="small">${esc(d.music_name || "keine")}</span>
          <button type="button" class="small ${d.music ? "" : "hidden"}" id="stMusicDel" aria-label="Musik entfernen">✕</button></div>
        <p class="hint">Nur Musik verwenden, an der du die Rechte hast (z. B. eigene oder frei lizenzierte Musik). Für TikTok und Reels wählst du Musik oft besser direkt in der App.</p></div>
      <div class="rng full"><label for="stVol">Musik-Lautstärke</label><input id="stVol" type="range" min="0" max="1" step="0.05" value="${d.music_volume}"><output>${Math.round(d.music_volume * 100)} %</output></div>
    </div>
  </details>
  <p class="small" id="stTotal" aria-live="polite"></p>
  <div class="row wrap">
    <button type="button" class="primary" id="stImg">🖼 Bilder mit Text erzeugen</button>
    <button type="button" class="primary" id="stVid" ${S.meta.ffmpeg ? "" : "disabled"}>🎬 Kurzvideo erzeugen</button>
    ${S.meta.ffmpeg ? "" : `<span class="badge bad">FFmpeg fehlt – Videos nicht möglich</span>`}
  </div>
  <ul id="stLog" class="log"></ul>
  <h3 id="hStudioRes">Studio-Ergebnisse</h3>
  <p class="hint">Mit dem runden Knopf zur Auswahl hinzufügen, um sie zu posten. Mit ⬇ herunterladen, z. B. für eine Twitch-Story.</p>
  <ul class="grid" id="studioGrid" aria-labelledby="hStudioRes"></ul>`;

  const sty = (k, v) => { d.style[k] = v; stSave(); renderPreview(); };
  $("#stFmt").onchange = e => { d.fmt = e.target.value; stSave(); renderPreview(); renderTotal(); };
  $("#stFit").onchange = e => { d.fit = e.target.value; stSave(); renderPreview(); };
  $("#stFont").onchange = e => sty("font", e.target.value);
  $("#stAlign").onchange = e => sty("align", e.target.value);
  $("#stSize").oninput = e => { e.target.nextElementSibling.textContent = e.target.value; sty("size", +e.target.value); };
  $("#stOp").oninput = e => { e.target.nextElementSibling.textContent = Math.round(e.target.value * 100) + " %"; sty("box_opacity", +e.target.value); };
  $("#stColor").oninput = e => sty("color", e.target.value);
  $("#stBox").oninput = e => sty("box", e.target.value);
  $("#stBold").onchange = e => sty("bold", e.target.checked);
  $("#stTake").onclick = () => { takeSelection(); renderSlides(); renderPreview(); announce(`${d.slides.length} Folien übernommen`); };
  $("#stOutro").onchange = e => { d.outro.on = e.target.checked; stSave(); renderTotal(); };
  $("#stOTitle").oninput = e => { d.outro.title = e.target.value; stSave(); };
  $("#stOText").oninput = e => { d.outro.text = e.target.value; stSave(); };
  $("#stODur").oninput = e => { d.outro.duration = +e.target.value || 3; stSave(); renderTotal(); };
  $("#stZoom").onchange = e => { d.zoom = e.target.checked; stSave(); };
  $("#stKeep").onchange = e => { d.keep_audio = e.target.checked; stSave(); };
  $("#stVol").oninput = e => { d.music_volume = +e.target.value; e.target.nextElementSibling.textContent = Math.round(d.music_volume * 100) + " %"; stSave(); };
  $("#stMusicBtn").onclick = () => $("#stMusic").click();
  $("#stMusic").onchange = async e => {
    const f = e.target.files[0]; if (!f) return; const fd = new FormData(); fd.append("file", f);
    try { const r = await api(`/api/projects/${S.project.id}/audio`, { method: "POST", body: fd });
      d.music = r.file; d.music_name = r.name; stSave(); $("#stMusicName").textContent = r.name; $("#stMusicDel").classList.remove("hidden"); announce("Musik hinzugefügt"); }
    catch (err) { toast(err.message); } e.target.value = "";
  };
  $("#stMusicDel").onclick = () => { d.music = null; d.music_name = ""; stSave(); $("#stMusicName").textContent = "keine"; $("#stMusicDel").classList.add("hidden"); $("#stMusicBtn").focus(); };
  $("#stImg").onclick = e => makeImages(e.currentTarget);
  $("#stVid").onclick = e => makeVideo(e.currentTarget);
}

function renderSlides() {
  const d = ST.data;
  $("#stCount").textContent = `(${d.slides.length})`;
  $("#stSlides").innerHTML = d.slides.map((s, k) => {
    const i = itemOf(s.id), thumb = i.kind === "video" ? (i.thumb ? fileUrl(i.thumb) : "") : fileUrl(i.thumb || i.file);
    return `<li data-k="${k}" class="${d.preview === k ? "cur" : ""}">
      <span class="n" aria-hidden="true">${k + 1}</span><img src="${thumb}" alt="">
      <div class="stfields">
        <div class="lbl" id="sll-${k}">Folie ${k + 1}: ${esc(i.label)} ${i.kind === "video" ? `(Video, ${Math.round(i.duration || 0)} s)` : ""}</div>
        <label class="sr-only" for="stt-${k}">Text auf Folie ${k + 1}</label>
        <textarea id="stt-${k}" rows="2" placeholder="Text auf dieser Folie (optional) – Zeilenumbruch erlaubt">${esc(s.text)}</textarea>
        <div class="row wrap" style="margin:4px 0 0">
          <label class="small">Position <select data-f="pos">${[["top", "oben"], ["middle", "Mitte"], ["bottom", "unten"]].map(([v, l]) => `<option value="${v}" ${s.pos === v ? "selected" : ""}>${l}</option>`).join("")}</select></label>
          <label class="small">${i.kind === "video" ? "Max. Sekunden" : "Sekunden"} <input data-f="duration" type="number" min="0.5" max="${i.kind === "video" ? Math.ceil(i.duration || 600) : 30}" step="0.5" value="${s.duration}" style="width:6em"></label>
        </div></div>
      <div class="btns" role="group" aria-labelledby="sll-${k}">
        <button type="button" class="small" data-a="pv" aria-label="Vorschau von Folie ${k + 1}">👁</button>
        <button type="button" class="small" data-a="up" aria-label="Nach oben" ${k === 0 ? "disabled" : ""}>↑</button>
        <button type="button" class="small" data-a="down" aria-label="Nach unten" ${k === d.slides.length - 1 ? "disabled" : ""}>↓</button>
        <button type="button" class="small" data-a="rm" aria-label="Folie entfernen">✕</button></div></li>`;
  }).join("") || `<li class="muted">Keine Folien. Wähle in Schritt 3 oder 4 Bilder/Videos aus und klicke auf „Aktuelle Auswahl übernehmen“.</li>`;
  $$("#stSlides li[data-k]").forEach(li => {
    const k = +li.dataset.k, s = d.slides[k];
    $("textarea", li).oninput = e => { s.text = e.target.value; stSave(); if (d.preview !== k) { d.preview = k; markCur(); } renderPreview(); };
    $("textarea", li).onfocus = () => { if (d.preview !== k) { d.preview = k; markCur(); renderPreview(); } };
    $("[data-f=pos]", li).onchange = e => { s.pos = e.target.value; stSave(); d.preview = k; markCur(); renderPreview(); };
    $("[data-f=duration]", li).oninput = e => { s.duration = +e.target.value || 3; stSave(); renderTotal(); };
    $$("[data-a]", li).forEach(b => b.onclick = () => {
      const a = b.dataset.a;
      if (a === "pv") { d.preview = k; markCur(); renderPreview(); announce(`Vorschau Folie ${k + 1}`); return; }
      if (a === "rm") { d.slides.splice(k, 1); d.preview = Math.max(0, Math.min(d.preview, d.slides.length - 1)); }
      else { const t = k + (a === "up" ? -1 : 1); [d.slides[k], d.slides[t]] = [d.slides[t], d.slides[k]]; d.preview = t;
             announce(`Folie jetzt an Position ${t + 1}`); }
      stSave(); renderSlides(); renderPreview();
      const nb = $(`#stSlides li[data-k="${d.preview}"] [data-a="${a}"]`); (nb && !nb.disabled ? nb : $(`#stSlides li[data-k="${d.preview}"] textarea`) || $("#stTake")).focus();
    });
  });
  renderTotal();
}
const markCur = () => $$("#stSlides li[data-k]").forEach(li => li.classList.toggle("cur", +li.dataset.k === ST.data.preview));

function renderPreview() {
  const d = ST.data, pv = $("#stPv"); if (!pv) return;
  const s = d.slides[d.preview], [W, H] = FMT_SIZE[d.fmt];
  pv.style.aspectRatio = `${W} / ${H}`;
  const k = `calc(var(--pvw) / ${W})`;
  if (!s) { pv.innerHTML = `<div class="stempty">Keine Folie</div>`; $("#stPvCap").textContent = ""; return; }
  const i = itemOf(s.id), src = i.kind === "video" ? (i.thumb ? fileUrl(i.thumb) : "") : fileUrl(i.file);
  const [top, bottom] = SAFE_ZONES[d.fmt], st = d.style;
  const just = { top: "flex-start", middle: "center", bottom: "flex-end" }[s.pos] || "flex-end";
  const hex = st.box.replace("#", ""), rgb = [0, 2, 4].map(o => parseInt(hex.slice(o, o + 2), 16)).join(",");
  pv.innerHTML = `${d.fit === "blur" ? `<img class="bg" src="${src}" alt="">` : ""}<img class="fg ${d.fit}" src="${src}" alt="">
    ${s.text.trim() ? `<div class="lay" style="inset:calc(${top} * ${k}) calc(64 * ${k}) calc(${bottom} * ${k});justify-content:${just}">
      <div class="t" style="font-family:${FONT_CSS[st.font]};font-size:calc(${st.size} * ${W / 1080} * ${k});color:${st.color};background:rgba(${rgb},${st.box_opacity});
        text-align:${st.align};font-weight:${st.bold ? 800 : 400};border-radius:calc(18 * ${k})">${esc(s.text).replace(/\n/g, "<br>")}</div></div>` : ""}`;
  $("#stPvCap").textContent = `Vorschau Folie ${d.preview + 1} von ${d.slides.length} · ${d.fmt}`;
  // Kontrast Text/Kasten (nur wenn Kasten deutlich sichtbar)
  const c = contrastRatio(st.color, st.box);
  $("#stContrast").innerHTML = st.box_opacity >= 0.5 ? `Kontrast Text/Kasten: <b>${c.toFixed(1)} : 1</b> <span class="badge ${c >= 4.5 ? "good" : "bad"}">${c >= 7 ? "AAA ✓" : c >= 4.5 ? "AA ✓" : "zu schwach"}</span>`
    : `Hinweis: Bei durchsichtigem Kasten hängt die Lesbarkeit vom Bild ab.`;
}
function contrastRatio(a, b) {
  const L = h => { const v = [0, 2, 4].map(o => parseInt(h.replace("#", "").slice(o, o + 2), 16) / 255).map(c => c <= 0.03928 ? c / 12.92 : ((c + 0.055) / 1.055) ** 2.4);
    return 0.2126 * v[0] + 0.7152 * v[1] + 0.0722 * v[2]; };
  const x = L(a), y = L(b); return (Math.max(x, y) + 0.05) / (Math.min(x, y) + 0.05);
}
function renderTotal() {
  const d = ST.data;
  let t = d.slides.reduce((a, s) => { const i = itemOf(s.id); return a + (i.kind === "video" ? Math.min(s.duration, i.duration || s.duration) : s.duration); }, 0);
  if (d.outro.on) t += d.outro.duration;
  const warn = Object.values(S.meta.studio.targets).filter(x => x.max && t > x.max && d.fmt === x.format).map(x => `${x.label}: max. ${x.max} s`);
  $("#stTotal").innerHTML = `Videolänge ca. <b>${Math.round(t)} s</b>${warn.length ? ` · <span class="badge ok">⚠ zu lang für ${esc(warn.join(", "))}</span>` : ""}`;
}

function layersOf(s) { return s.text.trim() ? [{ text: s.text, pos: s.pos }] : []; }

async function makeImages(btn) {
  const d = ST.data, imgs = d.slides.filter(s => itemOf(s.id).kind === "image");
  if (!imgs.length) return toast("Keine Bilder unter den Folien.");
  if (!imgs.some(s => s.text.trim()) && !confirm("Keine Folie hat Text. Trotzdem Bilder im gewählten Format erzeugen?")) return;
  busy(btn, true, "erzeuge …"); announce("Bilder werden erzeugt");
  try {
    const r = await api(`/api/projects/${S.project.id}/studio/images`, { json: { fmt: d.fmt, fit: d.fit, style: d.style,
      items: imgs.map(s => ({ id: s.id, layers: layersOf(s) })) } });
    S.project.items.push(...r.added.map(x => ({ alt: "", ...x })));
    renderGrids(); toast(`${r.added.length} Bild(er) erstellt`); announce(`${r.added.length} Bilder erstellt. Sie stehen unter Studio-Ergebnisse.`);
    $("#studioGrid .tile:last-child .pick")?.focus();
  } catch (e) { toast(e.message); } finally { busy(btn, false); }
}
async function makeVideo(btn) {
  const d = ST.data;
  if (!d.slides.length) return toast("Keine Folien.");
  busy(btn, true, "rendere …"); $("#stLog").innerHTML = ""; announce("Video wird erzeugt. Das kann etwas dauern.");
  try {
    await api(`/api/projects/${S.project.id}/studio/video`, { json: { fmt: d.fmt, fit: d.fit, style: d.style, zoom: d.zoom, keep_audio: d.keep_audio,
      music: d.music, music_volume: d.music_volume, outro: d.outro.on ? d.outro : null,
      slides: d.slides.map(s => ({ id: s.id, duration: s.duration, layers: layersOf(s) })) } });
    ST.btn = btn;
    S.project = await api(`/api/projects/${S.project.id}`); followJob();
  } catch (e) { toast(e.message); busy(btn, false); }
}
function studioJob(j, running) {
  $("#stLog").innerHTML = j.log.slice(-8).map(l => `<li>${esc(l)}</li>`).join("") + (j.error ? `<li class="badge bad" role="alert">${esc(j.error)}</li>` : "");
  if (!running && ST.btn) {
    busy(ST.btn, false); ST.btn = null; renderGrids();
    if (j.status === "done") { announce("Kurzvideo fertig. Es steht unter Studio-Ergebnisse."); toast("🎬 Kurzvideo fertig");
      $(`#studioGrid .tile[data-id="${S.project.studio_last}"] .pick`)?.focus(); }
    else announce("Fehler beim Erzeugen des Videos");
  }
}
