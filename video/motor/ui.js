// ===== Interfaz: editor de guion, reproductor y exportación =====
const $ = s => document.querySelector(s);
function h(tag, attrs, ...kids) {
  const e = document.createElement(tag);
  for (const k in attrs || {}) { const v = attrs[k]; if (v == null || v === false) continue; if (k.startsWith('on')) e.addEventListener(k.slice(2), v); else if (k === 'value') e.value = v; else if (k === 'checked') e.checked = !!v; else e.setAttribute(k, v === true ? '' : v); }
  for (const c of kids.flat()) if (c != null && c !== false) e.append(c.nodeType ? c : document.createTextNode(String(c)));
  return e;
}
let WK = null, TL = null, T = 0, playing = true, pace = 1, reelMode = false, lastT = 0, lastBlob = null, lastExt = 'mp4', busy = false, cancel = false;
const mediaMap = new Map();
const keyOf = it => (it.name || it.text || '').toLowerCase().trim();
const cv = $('#cv'), cx = cv.getContext('2d'), PS = cv.width / VW;
let dlPromise = null;
try { if (window.claude && typeof claude.use === 'function') dlPromise = claude.use('downloads'); } catch (e) { dlPromise = null; }

function store(k, v) { try { localStorage.setItem(k, v); } catch (e) { } }
function load(k) { try { return localStorage.getItem(k); } catch (e) { return null; } }

function rebuild(keepT = true) {
  TL = buildTimeline(WK, pace, { reel: reelMode });
  if (!keepT || T > TL.total) T = 0;
  $('#tot').textContent = TL.total.toFixed(1) + ' s';
  $('#scrub').max = TL.total.toFixed(2);
  const warn = TL.total > 90;
  $('#durinfo').textContent = 'Duración: ' + TL.total.toFixed(1) + ' s · ' + TL.scenes.length + ' escenas';
  $('#durwarn').hidden = !warn;
  const nb = activeBlocks(WK).length, ni = activeBlocks(WK).reduce((a, b) => a + b.items.filter(i => i.on !== false).length, 0);
  $('#summary').textContent = nb + (nb === 1 ? ' bloque' : ' bloques') + ' · ' + ni + (ni === 1 ? ' ejercicio' : ' ejercicios') + ' · ' + TL.total.toFixed(0) + ' s de vídeo';
  lastBlob = null; $('#saveRow').hidden = true; $('#fallback').hidden = true;
}
let rbTimer = 0; function rebuildSoon() { clearTimeout(rbTimer); rbTimer = setTimeout(() => rebuild(true), 180); }

function setWorkout(w) {
  for (const b of w.blocks) for (const it of b.items) { const m = mediaMap.get(keyOf(it)); if (m) it.media = m; }
  WK = w; rebuild(false); renderEditor();
}
function parseNow() {
  const src = $('#src').value; store('fnfsep-video-src', src);
  const w = parseWorkout(src);
  if (!w.blocks.length) { $('#parseMsg').textContent = 'No he encontrado bloques ni ejercicios. Revisa que el texto incluya las cabeceras (Calentamiento, Bloque 1…) y los ejercicios con sus cantidades.'; return; }
  $('#parseMsg').textContent = '';
  setWorkout(w); tab('guion');
}

// ---- Editor de guion ----
function fld(label, value, oninput, opts = {}) {
  const id = 'f' + Math.random().toString(36).slice(2, 8);
  const inp = opts.area ? h('textarea', { id, rows: opts.rows || 2, oninput: e => { oninput(e.target.value); rebuildSoon(); } }) : h('input', { id, type: 'text', value, placeholder: opts.ph || '', oninput: e => { oninput(e.target.value); rebuildSoon(); } });
  if (opts.area) inp.value = value || '';
  return h('label', { class: 'fld' + (opts.cls ? ' ' + opts.cls : ''), for: id }, h('span', {}, label), inp);
}
function eqSelect(it) {
  const s = h('select', { 'aria-label': 'Material', onchange: e => { it.eq = e.target.value; rebuildSoon(); } });
  for (const k of Object.keys(EQ)) s.append(h('option', { value: k }, EQ[k][0]));
  s.value = it.eq || 'bw'; return s;
}
function qtyText(it) { return it.qty ? it.qty + (it.unit ? ' ' + it.unit : '') : ''; }
function setQty(it, v) {
  const m = v.trim().match(/^(\d+\s*[x×]\s*\d+|\d+(?:[.,]\d+)?)\s*(.*)$/);
  if (!m) { it.qty = v.trim(); it.unit = ''; return; }
  it.qty = m[1].replace(/\s*[x×]\s*/, '×'); const u = m[2].toLowerCase().trim(); it.unit = (UNITS[u] ?? u).slice(0, 6);
}
let mediaTarget = null;
function mediaBtn(it, row) {
  const wrap = h('div', { class: 'media' });
  if (it.media) {
    wrap.append(h('span', { class: 'mname' }, (it.media.kind === 'video' ? 'Clip · ' : 'Foto · ') + it.media.name),
      h('button', { type: 'button', class: 'ghost sm', onclick: () => { mediaMap.delete(keyOf(it)); it.media = null; rebuild(true); renderEditor(); } }, 'Quitar'));
  } else wrap.append(h('button', { type: 'button', class: 'ghost sm', onclick: () => { mediaTarget = it; $('#file').click(); } }, 'Añadir clip o foto'));
  return wrap;
}
function itemCard(b, it, idx) {
  const row = h('div', { class: 'item' + (it.on === false ? ' off' : '') });
  const on = h('input', { type: 'checkbox', checked: it.on !== false, 'aria-label': 'Incluir ejercicio', onchange: e => { it.on = e.target.checked; row.classList.toggle('off', !it.on); rebuildSoon(); } });
  row.append(
    h('div', { class: 'irow' }, h('label', { class: 'chk' }, on, h('span', { class: 'num' }, String(idx + 1))), fld('Ejercicio', it.name || it.text, v => { it.name = v; if (it.text) it.text = v; }, { cls: 'grow' })),
    h('div', { class: 'irow three' }, fld('Cantidad', qtyText(it), v => setQty(it, v), { ph: 'Ej.: 80 m · 15 · 10 cal' }), fld('Carga', it.load, v => it.load = v, { ph: 'Ej.: 40 kg' }), h('label', { class: 'fld' }, h('span', {}, 'Material'), eqSelect(it))),
    h('div', { class: 'irow two' }, fld('Lado / RPE', [it.side, it.rpe].filter(Boolean).join(' · '), v => { const m = v.match(/RPE\s*\d+(?:[.,]\d)?/i); it.rpe = m ? m[0].toUpperCase() : ''; it.side = v.replace(/RPE\s*\d+(?:[.,]\d)?/i, '').replace(/[·,]/g, ' ').trim(); }, { ph: 'Ej.: por brazo · RPE 8' }), fld('Clave técnica', it.cue, v => it.cue = v, { ph: 'Ej.: pausa de 3 s abajo' })),
    h('div', { class: 'irow foot' }, mediaBtn(it, row),
      h('button', { type: 'button', class: 'ghost sm danger', onclick: () => { b.items.splice(b.items.indexOf(it), 1); rebuild(true); renderEditor(); } }, 'Eliminar'))
  );
  return row;
}
function blockCard(b, bi) {
  const fmtHint = h('span', { class: 'hint' }, b.fmt ? 'Detectado: ' + b.fmt.label : 'Sin formato (opcional)');
  const card = h('section', { class: 'block' + (b.on === false ? ' off' : '') },
    h('div', { class: 'bhead' },
      h('label', { class: 'chk' }, h('input', { type: 'checkbox', checked: b.on !== false, 'aria-label': 'Incluir bloque', onchange: e => { b.on = e.target.checked; card.classList.toggle('off', !b.on); rebuildSoon(); } }), h('span', { class: 'num' }, String.fromCharCode(65 + bi))),
      fld('Bloque', b.name, v => b.name = v, { cls: 'grow' })),
    h('div', { class: 'irow two' },
      h('div', {}, fld('Formato', b.fmtText, v => { b.fmtText = v; b.fmt = parseFmt(v); fmtHint.textContent = b.fmt ? 'Detectado: ' + b.fmt.label : 'Sin formato reconocido (EMOM 12, AMRAP 15, 5 RFT, 20/10, escalera 10 a 1, 5x5)'; }, { ph: 'Ej.: 3 RFT · EMOM 12 · 20/10' }), fmtHint),
      fld('Nota del bloque', b.note, v => b.note = v, { ph: 'Objetivo o pauta (opcional)' })),
    h('div', { class: 'items' }, b.items.map((it, i) => itemCard(b, it, i))),
    h('button', { type: 'button', class: 'ghost', onclick: () => { b.items.push({ qty: '', unit: '', name: 'Nuevo ejercicio', load: '', side: '', rpe: '', cue: '', eq: 'bw', on: true, text: '' }); rebuild(true); renderEditor(); } }, '+ Ejercicio')
  );
  return card;
}
function renderEditor() {
  const w = WK, root = $('#editor'); root.replaceChildren();
  root.append(
    h('div', { class: 'grid4' }, fld('Nº', w.num, v => w.num = v, { ph: '028' }), fld('Fecha', w.date, v => w.date = v, { ph: '28/11/2026' }), fld('Duración', w.dur, v => w.dur = v, { ph: '60 min' }), fld('Etiqueta', w.tag, v => w.tag = v, { ph: 'Genuino' })),
    fld('Título', w.title, v => w.title = v, { ph: 'Bloques separados por ·' }),
    fld('Estímulo buscado', w.goal, v => w.goal = v, { area: true, rows: 3 }),
    ...w.blocks.map((b, i) => blockCard(b, i)),
    h('button', { type: 'button', class: 'ghost', onclick: () => { w.blocks.push({ name: 'Bloque ' + (w.blocks.length + 1), fmtText: '', fmt: null, note: '', on: true, items: [{ qty: '10', unit: '', name: 'Nuevo ejercicio', load: '', side: '', rpe: '', cue: '', eq: 'bw', on: true, text: '' }] }); rebuild(true); renderEditor(); } }, '+ Bloque'),
    fld('Claves de ejecución (una por línea, máx. 3)', (w.keys || []).join('\n'), v => w.keys = v.split('\n').map(s => s.trim()).filter(Boolean), { area: true, rows: 3 }),
    fld('Texto de cierre', w.cta || '', v => w.cta = v, { ph: 'Registra cargas, esfuerzo y sensaciones en' }),
    h('div', { class: 'row' }, h('button', { type: 'button', class: 'ghost', onclick: copyJson }, 'Copiar guion en JSON'), h('span', { class: 'hint', id: 'copyMsg' }, 'Para guardarlo o para que ChatGPT lo genere con cada entreno'))
  );
}
async function copyJson() {
  const j = JSON.stringify(WK, (k, v) => k === 'media' ? undefined : v, 1);
  try { await navigator.clipboard.writeText(j); $('#copyMsg').textContent = 'Copiado.'; }
  catch (e) { $('#src').value = j; tab('entreno'); $('#parseMsg').textContent = 'No he podido usar el portapapeles: el JSON está en el cuadro de texto para que lo copies.'; }
}
$('#file').addEventListener('change', async e => {
  const f = e.target.files[0]; e.target.value = ''; if (!f || !mediaTarget) return;
  const url = URL.createObjectURL(f), isV = f.type.startsWith('video');
  let el;
  try {
    if (isV) { el = h('video', { muted: true, playsinline: true, loop: true, preload: 'auto' }); el.muted = true; el.src = url; await new Promise((ok, ko) => { el.onloadeddata = ok; el.onerror = () => ko(new Error('vídeo')); }); }
    else { el = new Image(); el.src = url; await el.decode(); }
  } catch (err) { $('#parseMsg').textContent = 'No he podido abrir ese archivo en este navegador.'; return; }
  const m = { kind: isV ? 'video' : 'image', el, name: f.name.length > 22 ? f.name.slice(0, 20) + '…' : f.name };
  mediaTarget.media = m; mediaMap.set(keyOf(mediaTarget), m); mediaTarget = null; rebuild(true); renderEditor();
});

// ---- Reproductor ----
function syncVideos(sc) {
  const cur = sceneMedia(sc, TL), all = [];
  for (const b of WK.blocks) for (const it of b.items) if (it.media && it.media.kind === 'video') all.push(it.media);
  for (const m of [WK.introMedia, WK.outroMedia]) if (m && m.kind === 'video') all.push(m);
  for (const m of all) {
    const v = m.el, act = playing && m === cur;
    if (act) { if (m.segs) { const want = mediaTime(m, T - sc.start); if (Math.abs(v.currentTime - want) > .3) v.currentTime = want; } if (v.paused) v.play().catch(() => { }); }
    else if (!v.paused && !all.some(o => o !== m && o.el === v && o === cur)) v.pause();
  }
}
function frame(now) {
  const dt = lastT ? Math.min(.1, (now - lastT) / 1000) : 0; lastT = now;
  if (TL && !busy) {
    if (playing) { T += dt; if (T >= TL.total) T = 0; }
    cx.setTransform(PS, 0, 0, PS, 0, 0); const sc = drawFrame(cx, TL, T); syncVideos(sc);
    $('#scrub').value = T.toFixed(2); $('#cur').textContent = T.toFixed(1);
  }
  requestAnimationFrame(frame);
}
$('#play').addEventListener('click', () => { playing = !playing; $('#play').textContent = playing ? 'Pausa' : 'Reproducir'; $('#play').setAttribute('aria-pressed', String(!playing)); });
$('#scrub').addEventListener('input', e => { T = +e.target.value; });
$('#restart').addEventListener('click', () => { T = 0; playing = true; $('#play').textContent = 'Pausa'; });

// ---- Pestañas ----
function tab(name) {
  for (const b of document.querySelectorAll('.tabs button')) { const on = b.dataset.tab === name; b.setAttribute('aria-selected', String(on)); }
  for (const p of document.querySelectorAll('.pane')) p.hidden = p.id !== 'p-' + name;
}
for (const b of document.querySelectorAll('.tabs button')) b.addEventListener('click', () => tab(b.dataset.tab));
for (const b of document.querySelectorAll('.pace button')) b.addEventListener('click', () => { pace = +b.dataset.p; for (const x of document.querySelectorAll('.pace button')) x.setAttribute('aria-pressed', String(x === b)); rebuild(true); });
$('#parse').addEventListener('click', parseNow);
$('#sample').addEventListener('click', () => { $('#src').value = SAMPLE; parseNow(); });
let stTimer = 0; $('#src').addEventListener('input', () => { clearTimeout(stTimer); stTimer = setTimeout(() => store('fnfsep-video-src', $('#src').value), 400); });

// ---- Exportación ----
async function pickCodec() {
  if (!('VideoEncoder' in window)) return null;
  for (const codec of ['avc1.640028', 'avc1.4d0028', 'avc1.42e028']) {
    try { const r = await VideoEncoder.isConfigSupported({ codec, width: VW, height: VH, bitrate: 9e6, framerate: 30 }); if (r.supported) return { codec, mux: 'avc' }; } catch (e) { }
  }
  try { const r = await VideoEncoder.isConfigSupported({ codec: 'vp09.00.40.08', width: VW, height: VH, bitrate: 9e6, framerate: 30 }); if (r.supported) return { codec: 'vp09.00.40.08', mux: 'vp9' }; } catch (e) { }
  return null;
}
function seekTo(v, t) {
  return new Promise(ok => { if (Math.abs(v.currentTime - t) < .002) return ok(); const done = () => { clearTimeout(to); v.removeEventListener('seeked', done); ok(); }; const to = setTimeout(done, 600); v.addEventListener('seeked', done); v.currentTime = t; });
}
async function prepMedia(T) {
  const sc = sceneAt(TL, T), m = sceneMedia(sc, TL);
  if (m && m.kind === 'video' && m.el.duration) await seekTo(m.el, mediaTime(m, T - sc.start));
}
function progress(k, msg) { $('#bar').style.width = (k * 100).toFixed(1) + '%'; $('#prog').textContent = msg; }
async function exportVideo() {
  if (busy) { cancel = true; return; }
  busy = true; cancel = false; lastBlob = null; $('#saveRow').hidden = true; $('#fallback').hidden = true; $('#exp').textContent = 'Cancelar';
  $('#progWrap').hidden = false; progress(0, 'Preparando…');
  for (const b of WK.blocks) for (const it of b.items) if (it.media && it.media.kind === 'video') it.media.el.pause();
  const can = document.createElement('canvas'); can.width = VW; can.height = VH; const c2 = can.getContext('2d', { alpha: false });
  const fps = 30, frames = Math.ceil(TL.total * fps), t0 = performance.now();
  try {
    const pick = await pickCodec();
    if (pick) {
      let err = null;
      const muxer = new Mp4Muxer.Muxer({ target: new Mp4Muxer.ArrayBufferTarget(), video: { codec: pick.mux, width: VW, height: VH, frameRate: fps }, fastStart: 'in-memory', firstTimestampBehavior: 'offset' });
      const enc = new VideoEncoder({ output: (ch, meta) => muxer.addVideoChunk(ch, meta), error: e => { err = e; } });
      const cfg = { codec: pick.codec, width: VW, height: VH, bitrate: 9e6, framerate: fps }; if (pick.mux === 'avc') cfg.avc = { format: 'avc' };
      enc.configure(cfg);
      for (let i = 0; i < frames; i++) {
        if (cancel || err) break;
        const t = i / fps; await prepMedia(t); drawFrame(c2, TL, t);
        const vf = new VideoFrame(can, { timestamp: Math.round(i * 1e6 / fps), duration: Math.round(1e6 / fps) });
        enc.encode(vf, { keyFrame: i % (fps * 2) === 0 }); vf.close();
        while (enc.encodeQueueSize > 6) await new Promise(r => setTimeout(r, 4));
        if (i % 5 === 0) { const el = (performance.now() - t0) / 1000, k = (i + 1) / frames; progress(k, 'Renderizando ' + Math.round(k * 100) + '% · quedan ' + Math.max(0, Math.round(el / k - el)) + ' s'); await new Promise(r => setTimeout(r, 0)); }
      }
      if (err) throw err;
      if (cancel) { enc.close(); progress(0, 'Cancelado.'); return; }
      await enc.flush(); enc.close(); muxer.finalize();
      lastBlob = new Blob([muxer.target.buffer], { type: 'video/mp4' }); lastExt = 'mp4';
      if (pick.mux === 'vp9') $('#codecNote').textContent = 'Este navegador no codifica H.264: el MP4 va en VP9. Si Instagram lo rechaza, expórtalo desde Chrome o Safari.';
    } else if (window.MediaRecorder && can.captureStream) {
      // Plan B: grabación en tiempo real
      const mime = ['video/mp4;codecs=avc1', 'video/mp4', 'video/webm;codecs=vp9', 'video/webm'].find(m => MediaRecorder.isTypeSupported(m));
      const rec = new MediaRecorder(can.captureStream(fps), { mimeType: mime, videoBitsPerSecond: 9e6 }), parts = [];
      rec.ondataavailable = e => e.data.size && parts.push(e.data);
      const stopped = new Promise(r => rec.onstop = r); rec.start(250); const s0 = performance.now();
      while (!cancel) { const t = (performance.now() - s0) / 1000; if (t >= TL.total) break; await prepMedia(t); drawFrame(c2, TL, t); progress(t / TL.total, 'Grabando en tiempo real ' + Math.round(t / TL.total * 100) + '%'); await new Promise(r => setTimeout(r, 1000 / fps)); }
      rec.stop(); await stopped; if (cancel) { progress(0, 'Cancelado.'); return; }
      lastExt = mime.includes('mp4') ? 'mp4' : 'webm'; lastBlob = new Blob(parts, { type: mime.split(';')[0] });
    } else throw new Error('Este navegador no puede generar vídeo. Prueba con Chrome o Safari actualizados.');
    const mb = (lastBlob.size / 1048576).toFixed(1).replace('.', ',');
    progress(1, 'Listo · ' + TL.total.toFixed(1) + ' s · ' + mb + ' MB · ' + ((performance.now() - t0) / 1000).toFixed(0) + ' s de render');
    $('#saveRow').hidden = false; $('#save').textContent = 'Guardar o compartir ' + lastExt.toUpperCase() + ' (' + mb + ' MB)';
  } catch (e) {
    progress(0, 'Error: ' + (e && e.message ? e.message : e));
  } finally { busy = false; $('#exp').textContent = 'Generar vídeo'; }
}
function fileName() { return 'FNF-SEP-' + (WK.num || 'entreno') + '-' + (WK.title || '').split('·')[0].trim().toLowerCase().replace(/[^a-z0-9áéíóúñ]+/gi, '-').replace(/^-|-$/g, '').slice(0, 30) + '.' + lastExt; }
async function saveVideo() {
  if (!lastBlob) return;
  const dl = dlPromise ? await dlPromise.catch(() => null) : null;
  if (!dl && !window.claude) {
    // navegador normal (web de GitHub): compartir en el móvil o descarga directa
    const file = new File([lastBlob], fileName(), { type: lastBlob.type || 'video/mp4' });
    try { if (navigator.canShare && navigator.canShare({ files: [file] })) { await navigator.share({ files: [file], title: fileName() }); $('#saveMsg').textContent = 'Listo.'; return; } } catch (e) { if (e && e.name === 'AbortError') return; }
    const a = document.createElement('a'); a.href = URL.createObjectURL(lastBlob); a.download = fileName(); document.body.append(a); a.click(); a.remove();
    $('#saveMsg').textContent = 'Descargado.'; return;
  }
  if (!dl) { showFallback('Este visor no permite descargar archivos. Abre el generador en el navegador (o en claude.ai desde el ordenador) para guardar el vídeo.'); return; }
  try { await dl.save({ filename: fileName(), data: lastBlob }); $('#saveMsg').textContent = 'Guardado. Ya puedes subirlo a Instagram, TikTok o a LAB.'; }
  catch (e) {
    const c = e && e.code;
    const msg = c === 'declined' ? 'Descarga cancelada.' : c === 'rate_limited' ? 'Hay otra descarga pendiente: espera un momento y vuelve a intentarlo.' : c === 'host_unavailable' ? 'Esta app no puede guardar archivos: abre el generador en el navegador o en el ordenador.' : c === 'too_large' ? 'El archivo es demasiado grande para este destino: prueba con el ritmo ágil.' : 'No se ha podido guardar (' + (c || 'error') + ').';
    $('#saveMsg').textContent = msg; if (c === 'host_unavailable' || c === 'unavailable') showFallback(msg);
  }
}
function showFallback(msg) { const v = $('#fbv'); v.src = URL.createObjectURL(lastBlob); $('#fbmsg').textContent = msg; $('#fallback').hidden = false; }
$('#exp').addEventListener('click', exportVideo);
$('#save').addEventListener('click', saveVideo);

// ---- Arranque ----
(async () => {
  try { await Promise.all(['700 100px Oswald', '600 100px Oswald', '500 100px Oswald', '500 30px "JetBrains Mono"', '700 30px "JetBrains Mono"'].map(f => document.fonts.load(f))); } catch (e) { }
  const saved = load('fnfsep-video-src');
  $('#src').value = saved && saved.trim() ? saved : SAMPLE;
  const w = parseWorkout($('#src').value); setWorkout(w.blocks.length ? w : parseWorkout(SAMPLE));
  tab('entreno'); requestAnimationFrame(frame);
})();
window.__fnf = { exportVideo, get blob() { return lastBlob; }, get tl() { return TL; }, seek: t => { T = t; playing = false; }, drawAt: (t, c) => { const k = c.getContext('2d'); drawFrame(k, TL, t); } };
