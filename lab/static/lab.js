// FNF-SEP LAB · comportamiento de portada y fichas
(function () {
  const $ = (s, r = document) => r.querySelector(s), $$ = (s, r = document) => Array.from(r.querySelectorAll(s));
  const CFG = window.LAB_CFG || {};
  const store = { get(k) { try { return localStorage.getItem(k); } catch (e) { return null; } }, set(k, v) { try { localStorage.setItem(k, v); } catch (e) { } } };

  // ---------- Portada: filtro y búsqueda ----------
  const list = $('#lista');
  if (list) {
    let tipo = 'todos';
    const q = $('#q'), items = $$('.item', list), empty = $('#vacio');
    const norm = s => (s || '').toLowerCase().normalize('NFD').replace(/[̀-ͯ]/g, '');
    const apply = () => {
      const t = norm(q.value); let n = 0;
      for (const it of items) { const ok = (tipo === 'todos' || it.dataset.tipo === tipo) && (!t || norm(it.dataset.txt).includes(t)); it.hidden = !ok; if (ok) n++; }
      empty.hidden = n > 0;
    };
    q.addEventListener('input', apply);
    for (const b of $$('.seg button')) b.addEventListener('click', () => { tipo = b.dataset.t; for (const x of $$('.seg button')) x.setAttribute('aria-pressed', String(x === b)); apply(); });
  }

  const wkEl = $('#wk'); if (!wkEl) return;
  const WK = JSON.parse(wkEl.textContent);
  const pageUrl = location.href.split('#')[0];

  // ---------- Compartir ----------
  const share = $('#compartir');
  if (share) share.addEventListener('click', async () => {
    const text = 'Entreno ' + WK.num + ' · ' + WK.titulo + ' ya está en FNF-SEP LAB. Cuando lo hagas, deja tus cargas y sensaciones aquí:';
    try { if (navigator.share) { await navigator.share({ title: 'FNF-SEP LAB · ' + WK.num, text, url: pageUrl }); return; } } catch (e) { if (e && e.name === 'AbortError') return; }
    location.href = 'https://wa.me/?text=' + encodeURIComponent(text + ' ' + pageUrl);
  });

  // ---------- Vídeo del entreno ----------
  let engineReady = null;
  function loadEngine() {
    if (!engineReady) engineReady = new Promise((ok, ko) => { const s = document.createElement('script'); s.src = CFG.base + 'assets/video-engine.js?v=' + CFG.v; s.onload = ok; s.onerror = () => ko(new Error('No se pudo cargar el motor de vídeo')); document.head.append(s); })
      .then(() => Promise.all(['700 100px Oswald', '600 100px Oswald', '500 100px Oswald', '500 30px "JetBrains Mono"', '700 30px "JetBrains Mono"'].map(f => document.fonts.load(f).catch(() => null))));
    return engineReady;
  }
  const NO_EJ = /^(total|objetivo|nota|notas|resultado|registro|cargas? de referencia|carga no indicada)\b/i;   // notas de la ficha que no son ejercicios
  function toEngine(wk) {
    const durTxt = (wk.duracion.match(/\d+\s*min/) || [])[0] || (wk.duracion_min ? wk.duracion_min + ' min' : '');
    const [y, m, d] = wk.fecha.split('-');
    const blocks = wk.bloques.map(b => {
      const items = b.instrucciones.filter(l => !NO_EJ.test(l.trim())).map(l => parseItem(l)).filter(it => it.name || it.qty).slice(0, 6);
      const fmt = parseFmt(b.formato) || parseFmt(b.titulo);
      return { name: b.titulo, fmtText: fmt ? fmt.label : (b.formato || ''), fmt, note: '', on: true, items };
    }).filter(b => b.items.length);
    const keys = (wk.claves['Claves de ejecución'] || []).slice(0, 2);
    return { num: wk.num, code: wk.code, title: wk.titulo, date: d && m && y ? d + '/' + m + '/' + y : wk.fecha, dur: durTxt, tag: wk.tipo, goal: wk.resumen, blocks, keys, cta: '' };
  }
  const vid = $('#video');
  let TL = null, T = 0, playing = true, raf = 0, last = 0, blob = null;
  const REEL = vid && vid.dataset.reel;
  async function openVideo() {
    vid.hidden = false; document.body.style.overflow = 'hidden';
    if (REEL) { $('#vframe').src = 'https://drive.google.com/file/d/' + encodeURIComponent(REEL) + '/preview'; return; }
    $('#vst').textContent = 'Preparando el vídeo…';
    try { await loadEngine(); } catch (e) { $('#vst').textContent = e.message; return; }
    if (!TL) TL = buildTimeline(toEngine(WK), .85);
    $('#vscrub').max = TL.total.toFixed(2); $('#vst').textContent = TL.total.toFixed(0) + ' s · generado a partir de la ficha';
    T = 0; playing = true; $('#vplay').textContent = 'Pausa'; last = 0; cancelAnimationFrame(raf); raf = requestAnimationFrame(loop);
  }
  function loop(now) {
    const dt = last ? Math.min(.1, (now - last) / 1000) : 0; last = now;
    if (playing) { T += dt; if (T >= TL.total) T = 0; }
    const cv = $('#vcv'), ctx = cv.getContext('2d'); ctx.setTransform(cv.width / VW, 0, 0, cv.height / VH, 0, 0); drawFrame(ctx, TL, T);
    $('#vscrub').value = T.toFixed(2);
    if (!vid.hidden) raf = requestAnimationFrame(loop);
  }
  function closeVideo() { vid.hidden = true; document.body.style.overflow = ''; cancelAnimationFrame(raf); if (REEL) $('#vframe').removeAttribute('src'); }
  if (vid) {
    $('#ver-video').addEventListener('click', openVideo);
    $('#vclose').addEventListener('click', closeVideo);
    document.addEventListener('keydown', e => { if (e.key === 'Escape' && !vid.hidden) closeVideo(); });
    if (!REEL) {
      $('#vplay').addEventListener('click', () => { playing = !playing; $('#vplay').textContent = playing ? 'Pausa' : 'Reproducir'; });
      $('#vscrub').addEventListener('input', e => { T = +e.target.value; });
      $('#vdl').addEventListener('click', exportMp4);
    }
  }
  async function exportMp4() {
    const btn = $('#vdl');
    if (blob) return saveBlob();
    if (!('VideoEncoder' in window)) { $('#vst').textContent = 'Este navegador no puede generar el MP4. Prueba con Chrome o Safari actualizados.'; return; }
    btn.disabled = true; playing = false;
    try {
      let codec = null;
      for (const c of ['avc1.640028', 'avc1.4d0028', 'avc1.42e028']) { try { if ((await VideoEncoder.isConfigSupported({ codec: c, width: VW, height: VH, bitrate: 8e6, framerate: 30 })).supported) { codec = c; break; } } catch (e) { } }
      if (!codec) throw new Error('Este navegador no codifica H.264.');
      const can = document.createElement('canvas'); can.width = VW; can.height = VH; const c2 = can.getContext('2d', { alpha: false });
      const muxer = new Mp4Muxer.Muxer({ target: new Mp4Muxer.ArrayBufferTarget(), video: { codec: 'avc', width: VW, height: VH, frameRate: 30 }, fastStart: 'in-memory', firstTimestampBehavior: 'offset' });
      let err = null; const enc = new VideoEncoder({ output: (ch, m) => muxer.addVideoChunk(ch, m), error: e => err = e });
      enc.configure({ codec, width: VW, height: VH, bitrate: 8e6, framerate: 30, avc: { format: 'avc' } });
      const frames = Math.ceil(TL.total * 30), t0 = performance.now();
      for (let i = 0; i < frames; i++) {
        drawFrame(c2, TL, i / 30);
        const vf = new VideoFrame(can, { timestamp: Math.round(i * 1e6 / 30), duration: Math.round(1e6 / 30) }); enc.encode(vf, { keyFrame: i % 60 === 0 }); vf.close();
        while (enc.encodeQueueSize > 6) await new Promise(r => setTimeout(r, 4));
        if (err) throw err;
        if (i % 10 === 0) { const k = (i + 1) / frames, el = (performance.now() - t0) / 1000; btn.textContent = 'Generando ' + Math.round(k * 100) + '%'; $('#vst').textContent = 'Quedan unos ' + Math.max(0, Math.round(el / k - el)) + ' s'; await new Promise(r => setTimeout(r, 0)); }
      }
      await enc.flush(); muxer.finalize();
      blob = new Blob([muxer.target.buffer], { type: 'video/mp4' });
      btn.textContent = 'Guardar o compartir MP4'; $('#vst').textContent = 'Listo: ' + (blob.size / 1048576).toFixed(1).replace('.', ',') + ' MB';
    } catch (e) { $('#vst').textContent = 'No se pudo generar: ' + (e.message || e); btn.textContent = 'Descargar MP4'; }
    btn.disabled = false; playing = true;
  }
  async function saveBlob() {
    const name = 'FNF-SEP-' + WK.num + '.mp4', file = new File([blob], name, { type: 'video/mp4' });
    try { if (navigator.canShare && navigator.canShare({ files: [file] })) { await navigator.share({ files: [file], title: name }); return; } } catch (e) { if (e && e.name === 'AbortError') return; }
    const a = document.createElement('a'); a.href = URL.createObjectURL(blob); a.download = name; document.body.append(a); a.click(); a.remove();
  }

  // ---------- Formulario de sensaciones ----------
  const form = $('#form');
  if (!form) return;
  const nameIn = form.elements.atleta, saved = store.get('fnf-atleta'), savedLvl = store.get('fnf-nivel');
  if (saved) nameIn.value = saved; if (savedLvl) form.elements.nivel.value = savedLvl;
  const msg = $('#fmsg');
  const show = (t, ok) => { msg.hidden = false; msg.className = 'msg' + (ok ? ' ok' : ''); msg.textContent = t; msg.scrollIntoView({ block: 'nearest', behavior: 'smooth' }); };
  form.addEventListener('submit', async e => {
    e.preventDefault();
    const f = form.elements, val = n => (f[n] && f[n].value || '').trim();
    const pick = n => { const c = form.querySelector('input[name="' + n + '"]:checked'); return c ? c.value : ''; };
    if (!val('atleta') || val('atleta').split(/\s+/).length < 2) return show('Escribe tu nombre y apellido para que el entrenador sepa de quién es la valoración.');
    if (!pick('completado') || !pick('rpe') || !pick('tecnica')) return show('Marca cómo lo completaste, tu esfuerzo (RPE) y tu técnica.');
    if (!f.acepta_servicio.checked) return show('Para guardar tu valoración necesitas aceptar el primer punto.');
    const cargas = $$('.load input', form).filter(i => i.value.trim()).map(i => i.dataset.label + ': ' + i.value.trim() + (/[a-z]/i.test(i.value) ? '' : ' kg'));
    if (val('otras_cargas')) cargas.push(val('otras_cargas'));
    const data = { web: val('web'), entreno: WK.num, titulo: WK.titulo, atleta: val('atleta'), nivel: val('nivel'), completado: pick('completado'),
      duracion_min: val('duracion_min'), rondas: val('rondas'), kcal: val('kcal'), metros: val('metros'), rpe: pick('rpe'), tecnica: pick('tecnica'),
      limitante: pick('limitante'), sensacion: pick('sensacion'), cargas: cargas.join('; '), variaciones: val('variaciones'), comentario: val('comentario'),
      acepta_servicio: f.acepta_servicio.checked, acepta_investigacion: f.acepta_investigacion.checked };
    store.set('fnf-atleta', data.atleta); store.set('fnf-nivel', data.nivel);
    if (!CFG.endpoint) return show('El formulario nuevo aún no está conectado a la hoja de respuestas. Mientras tanto, deja tu valoración en el LAB anterior (enlace al final de la página). Tus datos no se han enviado.');
    const btn = form.querySelector('button[type=submit]'); btn.disabled = true; btn.textContent = 'Enviando…';
    try {
      const ctl = new AbortController(), timer = setTimeout(() => ctl.abort(), 20000);
      let r;
      try { r = await fetch(CFG.endpoint, { method: 'POST', headers: { 'Content-Type': 'text/plain;charset=utf-8' }, body: JSON.stringify(data), signal: ctl.signal }); }
      catch (e) { throw new Error(e.name === 'AbortError' ? 'el servidor no responde' : 'sin conexión'); }
      finally { clearTimeout(timer); }
      const j = await r.json().catch(() => null);           // sin JSON = no guardado (p. ej. página de acceso de Google)
      if (!j || j.ok !== true) { const x = new Error((j && j.error) || 'respuesta no válida del servidor'); x.srv = !!(j && j.error); throw x; }
      form.reset(); nameIn.value = data.atleta; form.elements.nivel.value = data.nivel;
      show('¡Guardado! Gracias, ' + data.atleta.split(' ')[0] + '. Tu valoración ya está en manos del entrenador.', true);
    } catch (err) { show(err.srv ? err.message : 'No se ha podido enviar (' + (err.message || err) + '). Comprueba la conexión y vuelve a intentarlo.'); }
    btn.disabled = false; btn.textContent = 'Enviar mi valoración';
  });
})();
