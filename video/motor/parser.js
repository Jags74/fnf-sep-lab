// ===== Parser: texto de entreno FNF-SEP LAB -> guion estructurado =====
const EQ = {
  sled:['Trineo'], skierg:['SkiErg'], rower:['Remo ergómetro'], bike:['Bici de aire'], run:['Carrera'],
  rope:['Comba'], box:['Cajón'], wallball:['Balón medicinal'], farmer:['Farmer'], kb:['Kettlebell'],
  db:['Mancuernas'], cable:['Polea'], machine:['Máquina'], pullup:['Barra fija / anillas'], barbell:['Barra'],
  band:['Banda'], sandbag:['Saco'], bw:['Peso corporal']
};
const EQ_RULES = [
  ['sled', /trineo|sled/],
  ['skierg', /ski ?erg/],
  ['bike', /\bbici|bike|assault|airbike|\becho\b/],
  ['rope', /comba|double ?unders?|\bdu\b|single ?unders?/],
  ['wallball', /wall ?balls?|bal[oó]n|med(icine)? ?ball/],
  ['farmer', /farmer|granjero/],
  ['kb', /kettlebell|\bkb\b|pesa rusa|swing|turkish/],
  ['db', /mancuerna|\bdb\b|dumbbell|\bhex|hammer|martillo/],
  ['cable', /polea|cable|jal[oó]n|pulldown|face ?pull/],
  ['machine', /m[aá]quina|prensa|leg (curl|extension|press)|curl femoral|extensi[oó]n de (cu[aá]driceps|piernas?)|chest press|press (de pecho )?sentado|remo sentado|abductor|aductor|gemelo|calf|talones/],
  ['box', /caj[oó]n|box ?(jump|step)|step[- ]?ups?/],
  ['pullup', /dominada|pull[- ]?ups?|chin[- ]?ups?|toes|t2b|muscle|anillas|rings?\b|barra fija/],
  ['bw', /air ?squats?|burpees?|zancada|lunges?|flexi[oó]n|flexiones|push[- ]?ups?|sit[- ]?ups?|plancha|wall sit|isom[eé]tric|jumping|wall walks?|\bww\b|sentadilla (libre|al aire)/],
  ['barbell', /barra|snatch|arrancada|clean|cargada|jerk|envi[oó]n|thruster|sentadilla|squat|peso muerto|deadlift|press (banca|militar)|bench|hip thrust|good morning|overhead/],
  ['sandbag', /saco|sandbag/],
  ['band', /banda|goma|el[aá]stic/],
];
function guessEq(name, unit) {
  const s = (name || '').toLowerCase();
  if (/\bremo\b|\brow(er|ing)?\b|concept/.test(s) && (/^(m|km|cal)$/i.test(unit || '') || /erg[oó]metro|concept|rower/.test(s))) return 'rower';
  if (/carrera|correr|\brun\b|running/.test(s)) return 'run';
  for (const [k, re] of EQ_RULES) if (re.test(s)) return k;
  if (/^(m|km)$/i.test(unit || '') && !s.trim()) return 'run';
  return 'bw';
}

const RE_BLOCK = /^(?:[A-H][).:]\s+)?(calentamiento|activaci[oó]n|warm[\s-]?up|movilidad|bloque\b|block\b|parte\b|wod\b|metcon\b|fuerza\b|t[eé]cnica\b|accesorios?\b|core\b|finisher\b|enfriamiento|vuelta a la calma|cool[\s-]?down|cash[\s-]?out|buy[\s-]?in)/i;
const RE_IGNORE = /^(estructura de la sesi[oó]n|entrenamiento|sesi[oó]n del d[ií]a|ver entrenamiento|fnf-sep lab|entrenamientos del grupo|entrenador|claves, adaptaciones y objetivo|capacidades|patr[oó]n dominante)$/i;
const RE_SKIP = /^(registro de referencia|¿?c[oó]mo te ha ido|tus impresiones|adaptaciones\b|valoraci[oó]n|nombre( y apellidos?)?\b|esfuerzo global|deja tus|enviar|feedback)/i;
const RE_KEYS = /^(claves( de ejecuci[oó]n)?|ajustes que conservan el est[ií]mulo|notas?( del entrenador)?|pautas?)\s*[:·\-–]?\s*$/i;
const RE_GOAL = /^(objetivo|est[ií]mulo buscado|est[ií]mulo|orientaci[oó]n)\s*[:·\-–]\s*(.+)$/i;
const RE_NOTE = /^(nota|ojo|importante|tip|referencia|pauta|alterna[r]?|realiza|completa|entre (estaciones|rondas|bloques)|tras\b|descanso\b)/i;

function parseFmt(s) {
  if (!s) return null;
  const t = s.replace(/[’´]/g, "'").replace(/[”]/g, '"');
  let m, cap = null;
  if ((m = t.match(/(?:time\s*cap|\bcap|l[ií]mite)\s*:?\s*(\d+)/i))) cap = +m[1];
  if (/tabata|t[aá]bata/i.test(t)) return { type: 'interval', work: 20, rest: 10, n: 8, label: 'TÁBATA 20/10' };
  if ((m = t.match(/\bE(\d)?MOM\s*(?:x\s*)?(\d+)?/i))) { const ev = +(m[1] || 1), mi = +(m[2] || 0); return { type: 'emom', every: ev, min: mi, label: (ev > 1 ? 'E' + ev + 'MOM' : 'EMOM') + (mi ? ' ' + mi + "'" : '') }; }
  if ((m = t.match(/cada\s*(\d+)\s*'?\s*(?:min)?\s*(?:durante|x)\s*(\d+)/i))) return { type: 'emom', every: +m[1], min: +m[2], label: 'E' + m[1] + 'MOM ' + m[2] + "'" };
  if ((m = t.match(/\bAMRAP\s*(\d+)?/i))) return { type: 'amrap', min: +(m[1] || 0), label: 'AMRAP' + (m[1] ? ' ' + m[1] + "'" : '') };
  if ((m = t.match(/(\d+)\s*(?:RFT|rondas? por tiempo|rounds? for time)/i))) return { type: 'rft', n: +m[1], cap, label: m[1] + ' RFT' };
  if ((m = t.match(/(escalera|ladder)[^\d]*(\d+)\s*(?:a|-|→|>|–|al)\s*(\d+)/i))) return { type: 'ladder', from: +m[2], to: +m[3], label: 'ESCALERA ' + m[2] + '→' + m[3] };
  if ((m = t.match(/(\d+)\s*(?:rondas|rounds?|vueltas|series)\b/i))) return { type: 'rounds', n: +m[1], cap, label: m[1] + ' RONDAS' };
  if ((m = t.match(/(\d{1,3})\s*(?:s|seg|")?\s*(?:\/|on\s*[\/:]?|\+)\s*(\d{1,3})\s*(?:s|seg|")?\s*(?:off)?/i)) && /\/|on|s\b|"/.test(m[0])) {
    const w = +m[1], r = +m[2];
    if (w >= 5 && r >= 5 && w <= 300 && r <= 300) { const n = (t.match(/[x×]\s*(\d+)/) || [])[1]; return { type: 'interval', work: w, rest: r, n: +(n || 0), label: w + '"/' + r + '"' + (n ? ' ×' + n : '') }; }
  }
  if ((m = t.match(/(\d{1,2})\s*[x×]\s*(\d{1,3})\b(?!\s*(kg|lb))/i))) return { type: 'sets', n: +m[1], reps: +m[2], label: m[1] + '×' + m[2] };
  if (/for time|por tiempo/i.test(t)) return { type: 'fortime', cap, label: 'FOR TIME' + (cap ? ' · CAP ' + cap + "'" : '') };
  return null;
}

function isFmtOnly(l) {
  if (!parseFmt(l) || l.length > 48) return false;
  const rest = l.replace(/tabata|t[aá]bata|e\d?mom|amrap|rft|rondas?|rounds?|vueltas|series|por tiempo|for time|time ?cap|cap|escalera|ladder|descendente|ascendente|cada|durante|minutos?|min|seg|on|off|al|x|a\b/gi, '').replace(/[\d\s'"’”·:\/+×→>–\-.,()]+/g, ' ').trim();
  return rest.split(/\s+/).filter(x => x.length > 2).length === 0;
}
function cap1(s) { s = s.trim(); return s.charAt(0).toUpperCase() + s.slice(1); }
const UNITS = { cal: 'cal', calorias: 'cal', 'calorías': 'cal', kcal: 'cal', km: 'km', m: 'm', metros: 'm', mts: 'm', mt: 'm', s: 's', seg: 's', '"': 's', min: 'min', "'": 'min', reps: '', rep: '', 'rep.': '' };

function parseItem(raw) {
  let s = raw.replace(/^[-•*·–—▪►>]+\s*/, '').replace(/^\d+[.)]\s+(?=\D)/, '').replace(/[’´]/g, "'").replace(/[”]/g, '"').trim();
  const it = { qty: '', unit: '', name: '', load: '', side: '', rpe: '', cue: '', eq: '', on: true, text: '' };
  const orig = s;
  let protocol = '';
  // nombre: detalle  (p. ej. «Wall sit: 20 s + 10 s zancadas»)
  const colon = s.match(/^([^:\d][^:]{1,48}):\s*(.+)$/);
  if (colon) { s = colon[1] + ' ' + colon[2]; protocol = colon[2]; }
  // paréntesis: carga (9/6 kg) o clave
  const cues = [];
  let m = s.match(/\(([^)]*)\)/g);
  if (m) for (const p of m) {
    const c = p.slice(1, -1).trim();
    const lm = c.match(/^(\d+(?:[.,]\d+)?(?:\s*\/\s*\d+(?:[.,]\d+)?)?)\s*(kg|lb)$/i);
    if (lm) it.load = lm[1].replace(/\s+/g, '') + ' ' + lm[2].toLowerCase(); else if (c) cues.push(c);
    s = s.replace(p, ' ');
  }
  // RPE
  m = s.match(/@?\s*RPE\s*(\d+(?:[.,]\d)?)/i); if (m) { it.rpe = 'RPE ' + m[1]; s = s.replace(m[0], ' '); }
  // cargas (2 × 20 kg, 40 kg, 15 kg por lado, 75 %)
  m = s.match(/(?:(\d+)\s*[x×]\s*)?(\d+(?:[.,]\d+)?(?:\/\d+(?:[.,]\d+)?)?)\s*(kg|lb)\b(\s*(?:\/|por|x|cada)\s*(?:lado|mano|brazo))?/i);
  if (m && !it.load) { it.load = (m[1] ? m[1] + '×' : '') + m[2] + ' ' + m[3].toLowerCase() + (m[4] ? '/lado' : ''); s = s.replace(m[0], ' '); }
  else if (m) s = s.replace(m[0], ' ');
  m = s.match(/@\s*(\d{2,3})\s*%|(\d{2,3})\s*%/); if (m && !it.load) { it.load = (m[1] || m[2]) + '%'; s = s.replace(m[0], ' '); }
  // pausas / tempo -> clave
  m = s.match(/(con\s+)?pausa[^·,;]*?\d+\s*(?:s|seg|")[^·,;]*/i); if (m) { cues.unshift(m[0].replace(/^con\s+/i, '').trim()); s = s.replace(m[0], ' '); }
  m = s.match(/tempo\s*[\d-xX]{4,7}/i); if (m) { cues.push(m[0]); s = s.replace(m[0], ' '); }
  // lado de las repeticiones
  m = s.match(/\b(por|cada|\/)\s*(brazo|pierna|lado|mano)\b|\bc\/u\b/i);
  if (m) { it.side = m[2] ? 'por ' + m[2].toLowerCase() : 'cada uno'; s = s.replace(m[0], ' '); }
  // cantidad al inicio
  s = s.replace(/\s+/g, ' ').trim();
  m = s.match(/^(\d{1,2})\s*[x×]\s*(\d{1,3})\b/);
  if (m) { it.qty = m[1] + '×' + m[2]; s = s.slice(m[0].length); }
  else if ((m = s.match(/^(\d+(?:[.,]\d+)?)\s*(calor[ií]as|cal|kcal|km|metros|mts?|m|seg|s|"|min|'|reps?\.?)?(?=\s|$|[^\wáéíóúñ])/i))) {
    it.qty = m[1].replace(/\.(?=\d{3}\b)/, ''); it.unit = UNITS[(m[2] || '').toLowerCase()] ?? ''; s = s.slice(m[0].length);
  } else if ((m = s.match(/\b(\d{1,2})\s*[x×]\s*(\d{1,3})\b/)) && !protocol) {
    it.qty = m[1] + '×' + m[2]; s = s.replace(m[0], ' ');
  } else if ((m = s.match(/\s(\d+(?:[.,]\d+)?)\s*(cal|km|m|s|seg|min)\b/i)) && !protocol && s.split(' ').length <= 6) {
    it.qty = m[1]; it.unit = UNITS[m[2].toLowerCase()] ?? ''; s = s.replace(m[0], ' ');
  }
  if (protocol) {
    // el protocolo va como clave; el nombre es lo de antes de los dos puntos
    s = colon[1].replace(/(?:(\d+)\s*[x×]\s*)?(\d+(?:[.,]\d+)?(?:\/\d+)?)\s*(kg|lb)\b/i, ' ').replace(/@?\s*\d{2,3}\s*%/, ' ');
    const pr = protocol.replace(/\(([^)]*)\)/g, '').replace(/(?:(\d+)\s*[x×]\s*)?(\d+(?:[.,]\d+)?)\s*(kg|lb)\b/i, '').replace(/\s+/g, ' ').replace(/\s+([.,;:])/g, '$1').trim().replace(/^[·,;\-–]\s*/, '').replace(/[.,;:]+$/, '');
    if (pr) cues.unshift(pr);
    if (!it.qty) { const q = protocol.match(/^(\d+(?:[.,]\d+)?)\s*(cal|km|m|s|seg|min)\b/i); if (q && !/\+/.test(protocol)) { it.qty = q[1]; it.unit = UNITS[q[2].toLowerCase()] ?? ''; } }
  }
  s = s.replace(/^\s*(x|de)\s+/i, '').replace(/[·•|;,@]+/g, ' ').replace(/\s+/g, ' ').replace(/^[\s\-–:]+|[\s\-–:.]+$/g, '').trim();
  it.name = s ? cap1(s) : '';
  it.cue = cues.filter(Boolean).map(cap1).join(' · ');
  if (!it.qty && !it.load && it.name.split(' ').length > 5) { it.text = cap1(orig); it.name = it.text; }
  it.eq = guessEq(it.name + ' ' + raw, it.unit);
  return it;
}

function newBlock(name) { return { name: name, fmt: parseFmt(name), fmtText: '', note: '', items: [], on: true }; }

function cleanBlockName(h) {
  let n = h.replace(/^[A-H][).:]\s+/, '').replace(/\s*\((sesi[oó]n del d[ií]a)\)\s*/i, ' ');
  const f = parseFmt(n);
  if (f) {
    // quita el formato del nombre si va detrás de un separador
    const parts = n.split(/\s*[·:|–—]\s*|\s+-\s+/);
    if (parts.length > 1) { const keep = parts.filter(p => !parseFmt(p)); if (keep.length) n = keep.join(' · '); }
  }
  return n.replace(/\s+/g, ' ').trim();
}

function parseWorkout(text) {
  text = (text || '').trim();
  if (text.startsWith('{')) { try { return normWorkout(JSON.parse(text)); } catch (e) { /* sigue como texto */ } }
  const lines = text.split(/\r?\n/).map(l => l.trim()).filter(Boolean);
  const w = { num: '', code: '', title: '', date: '', dur: '', tag: '', goal: '', blocks: [], keys: [], cta: '' };
  let mode = 'head', blk = null;
  for (let raw of lines) {
    const l = raw.replace(/\s+/g, ' ');
    if (RE_IGNORE.test(l)) continue;
    if (RE_SKIP.test(l)) { mode = 'skip'; continue; }
    if (RE_KEYS.test(l)) { mode = 'keys'; continue; }
    let m = l.match(RE_GOAL);
    if (m) { if (blk && mode === 'block') blk.note = cap1(m[2]); else if (!w.goal) w.goal = cap1(m[2]); continue; }
    if (/^totales?\b|^volumen\b/i.test(l)) continue;
    const lm = l.match(/^([A-H])[).]\s+(.+)$/);
    if ((RE_BLOCK.test(l) && l.length < 70 && !/^\d/.test(l)) || lm) {
      blk = newBlock(cleanBlockName(l)); blk.fmt = parseFmt(l); blk.fmtText = blk.fmt ? blk.fmt.label : ''; w.blocks.push(blk); mode = 'block';
      // «A) Back squat 5x5» -> el bloque trae el ejercicio en la misma línea
      if (lm && !RE_BLOCK.test(lm[2])) {
        blk.name = 'Bloque ' + lm[1];
        if (!isFmtOnly(lm[2])) { const it = parseItem(lm[2]); if (it.name) blk.items.push(it); }
      }
      continue;
    }
    if (mode === 'skip') continue;
    if (mode === 'keys') { if (w.keys.length < 4) w.keys.push(cap1(l.replace(/^[-•*·–—]\s*/, ''))); continue; }
    if (mode === 'head') {
      m = l.match(/FNF-SEP-(\d{4})-(\d{2,3})/i); if (m) { w.code = m[0].toUpperCase(); w.num = w.num || m[2].padStart(3, '0'); }
      const dm = l.match(/(\d{1,2})[\/.\-](\d{1,2})[\/.\-](\d{2,4})/);
      const du = l.match(/(\d{2,3})\s*min\b/i);
      const tg = l.match(/\b(genuino|short|adaptable)\b/i);
      if (dm) w.date = dm[0].replace(/[.\-]/g, '/');
      if (du && !w.dur) w.dur = du[1] + ' min';
      if (tg && !w.tag) w.tag = cap1(tg[1].toLowerCase());
      if (m || dm || /^duraci[oó]n/i.test(l)) continue;
      if (!w.title && l.length > 3 && !(du && l.length < 20) && !/^(genuino|short|adaptable)(\s*·.*)?$/i.test(l)) {
        const nm = l.match(/^\s*(?:n[º°o]\.?\s*|#\s*)?(\d{2,3})\s*[·\-–:|]\s*(.+)$/i);
        if (nm) { w.num = w.num || nm[1].padStart(3, '0'); w.title = nm[2].trim(); } else w.title = l;
      }
      continue;
    }
    // dentro de un bloque
    if (!blk) continue;
    if (isFmtOnly(l)) {
      const f = parseFmt(l);
      if (!blk.items.length && !blk.fmt) { blk.fmt = f; blk.fmtText = f.label; }
      else { blk = newBlock('Bloque ' + (w.blocks.length + 1)); blk.fmt = f; blk.fmtText = f.label; w.blocks.push(blk); }
      continue;
    }
    if (RE_NOTE.test(l) && !/^\d/.test(l)) { blk.note = blk.note ? blk.note + ' ' + cap1(l) : cap1(l); continue; }
    const it = parseItem(l);
    if (it.name || it.qty) blk.items.push(it);
  }
  w.blocks = w.blocks.filter(b => b.items.length);
  if (!w.blocks.length) {
    // sin cabeceras de bloque: todo es una sesión
    const b = newBlock('Sesión'); for (const l of lines) { const it = parseItem(l); if (it.qty && it.name) b.items.push(it); }
    if (b.items.length) w.blocks.push(b);
  }
  return w;
}

function normWorkout(j) {
  const w = { num: String(j.num || j.numero || ''), code: j.code || '', title: j.title || j.titulo || '', date: j.date || j.fecha || '', dur: j.dur || j.duracion || '', tag: j.tag || j.etiqueta || '', goal: j.goal || j.objetivo || '', keys: j.keys || j.claves || [], cta: j.cta || '', blocks: [] };
  for (const b of (j.blocks || j.bloques || [])) {
    const fmtText = b.fmtText || b.formato || (b.fmt && b.fmt.label) || '';
    const nb = { name: b.name || b.nombre || 'Bloque', fmtText, fmt: parseFmt(fmtText) || (b.fmt && b.fmt.type ? b.fmt : null), note: b.note || b.nota || '', on: b.on !== false, items: [] };
    for (const i of (b.items || b.ejercicios || [])) {
      const it = Object.assign({ qty: '', unit: '', name: '', load: '', side: '', rpe: '', cue: '', eq: '', on: true, text: '' }, i);
      it.qty = String(it.qty ?? ''); if (!it.eq || !EQ[it.eq]) it.eq = guessEq(it.name, it.unit); nb.items.push(it);
    }
    w.blocks.push(nb);
  }
  return w;
}
