// ===== Motor de vídeo FNF-SEP: guion -> fotogramas en canvas =====
const VW = 1080, VH = 1920, MX = 84;
const C = { bg: '#08090b', ink: '#f3ede2', dim: '#8d877c', amb: '#f0a23b', amb2: '#ffc56a', bur: '#7d1d2c', line: 'rgba(243,237,226,0.12)', card: 'rgba(243,237,226,0.035)' };
const FD = '"Oswald", Impact, "Arial Narrow", sans-serif', FM = '"JetBrains Mono", ui-monospace, Menlo, monospace';
const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
const eo = t => 1 - Math.pow(1 - t, 3);
const eio = t => t < .5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2;
const ap = (t, d = 0, len = .45) => eo(clamp((t - d) / len));
const UP = s => (s || '').toLocaleUpperCase('es');
function setF(ctx, w, size, mono) { ctx.font = w + ' ' + Math.round(size) + 'px ' + (mono ? FM : FD); }
function wrapLines(ctx, text, maxW) {
  const words = String(text || '').split(/\s+/).filter(Boolean), out = []; let cur = '';
  for (const w of words) { const t = cur ? cur + ' ' + w : w; if (ctx.measureText(t).width <= maxW || !cur) cur = t; else { out.push(cur); cur = w; } }
  if (cur) out.push(cur); return out;
}
function fitWrap(ctx, text, maxW, maxLines, size, min, w, mono) {
  let s = size, lines;
  for (; s >= min; s -= 4) { setF(ctx, w, s, mono); lines = wrapLines(ctx, text, maxW); if (lines.length <= maxLines && lines.every(l => ctx.measureText(l).width <= maxW)) return { size: s, lines }; }
  setF(ctx, w, min, mono); lines = wrapLines(ctx, text, maxW);
  if (lines.length > maxLines) { lines = lines.slice(0, maxLines); lines[maxLines - 1] = lines[maxLines - 1].replace(/\s*\S*$/, '') + '…'; }
  return { size: min, lines };
}
function fitOne(ctx, text, maxW, size, min, w, mono) { let s = size; for (; s > min; s -= 4) { setF(ctx, w, s, mono); if (ctx.measureText(text).width <= maxW) return s; } setF(ctx, w, min, mono); return min; }
function rr(ctx, x, y, w, h, r) { ctx.beginPath(); ctx.moveTo(x + r, y); ctx.arcTo(x + w, y, x + w, y + h, r); ctx.arcTo(x + w, y + h, x, y + h, r); ctx.arcTo(x, y + h, x, y, r); ctx.arcTo(x, y, x + w, y, r); ctx.closePath(); }
function chip(ctx, x, y, text, fill, size = 30) {
  setF(ctx, 700, size, true); const tw = ctx.measureText(text).width, h = size * 1.9, w = tw + size * 1.3;
  rr(ctx, x, y, w, h, h / 2);
  if (fill) { ctx.fillStyle = C.amb; ctx.fill(); ctx.fillStyle = C.bg; } else { ctx.strokeStyle = 'rgba(243,237,226,.35)'; ctx.lineWidth = 2.5; ctx.stroke(); ctx.fillStyle = C.ink; }
  ctx.textBaseline = 'middle'; ctx.fillText(text, x + size * .65, y + h / 2 + 1); ctx.textBaseline = 'alphabetic';
  return w;
}

// ---- Pictogramas de material (trazo, caja unitaria centrada) ----
const ICONS = {
  barbell(c) { L(c, -.47, 0, .47, 0); FR(c, -.37, -.25, .07, .5); FR(c, -.29, -.17, .05, .34); FR(c, .30, -.25, .07, .5); FR(c, .24, -.17, .05, .34); L(c, -.2, -.07, -.2, .07); L(c, .2, -.07, .2, .07); },
  db(c) { c.lineWidth = .07; L(c, -.18, 0, .18, 0); c.lineWidth = .045; FR(c, -.38, -.17, .18, .34, .05); FR(c, .2, -.17, .18, .34, .05); },
  kb(c) { c.beginPath(); c.arc(0, .12, .27, 0, Math.PI * 2); c.stroke(); c.globalAlpha *= .18; c.fill(); c.globalAlpha /= .18; c.beginPath(); c.moveTo(-.19, -.06); c.bezierCurveTo(-.26, -.46, .26, -.46, .19, -.06); c.stroke(); },
  sled(c) { c.beginPath(); c.moveTo(-.44, .3); c.lineTo(.3, .3); c.quadraticCurveTo(.44, .3, .44, .18); c.stroke(); L(c, -.26, .3, -.26, .02); L(c, .14, .3, .14, .02); L(c, -.26, .02, .14, .02); L(c, -.26, .02, -.42, -.38); L(c, -.16, .02, -.32, -.38); L(c, -.04, .02, -.04, -.26); FR(c, -.16, -.12, .24, .07); FR(c, -.13, -.21, .18, .07); },
  skierg(c) { SR(c, -.08, -.46, .16, .84, .03); L(c, -.3, .4, .3, .4); c.beginPath(); c.arc(0, -.36, .05, 0, Math.PI * 2); c.stroke(); L(c, -.04, -.31, -.26, .04); L(c, .04, -.31, .26, .04); FR(c, -.33, .04, .13, .055); FR(c, .2, .04, .13, .055); },
  rower(c) { L(c, -.46, .24, .32, .24); c.beginPath(); c.arc(.3, .04, .18, 0, Math.PI * 2); c.stroke(); c.beginPath(); c.arc(.3, .04, .05, 0, Math.PI * 2); c.fill(); FR(c, -.24, .12, .17, .08); L(c, .06, .24, .13, -.04); L(c, -.42, .24, -.42, .34); L(c, .34, .24, .38, .34); },
  bike(c) { c.beginPath(); c.arc(.2, .1, .22, 0, Math.PI * 2); c.stroke(); for (let i = 0; i < 4; i++) { const a = i * Math.PI / 4; L(c, .2 + Math.cos(a) * .2, .1 + Math.sin(a) * .2, .2 - Math.cos(a) * .2, .1 - Math.sin(a) * .2); } L(c, -.4, .36, .38, .36); L(c, -.26, .36, -.12, -.06); L(c, -.12, -.06, .2, .1); FR(c, -.22, -.13, .18, .06); L(c, .04, -.34, .08, -.06); L(c, -.04, -.34, .14, -.34); },
  run(c) { c.beginPath(); c.arc(.08, -.37, .075, 0, Math.PI * 2); c.fill(); P(c, [[.04, -.27], [-.06, .04]]); P(c, [[.02, -.2], [-.16, -.1], [-.25, -.21]]); P(c, [[.02, -.2], [.15, -.06], [.27, -.13]]); P(c, [[-.06, .04], [.12, .17], [.11, .4]]); P(c, [[-.06, .04], [-.17, .23], [-.36, .27]]); L(c, -.47, -.14, -.35, -.14); L(c, -.47, 0, -.31, 0); },
  bw(c) { c.beginPath(); c.arc(0, -.35, .075, 0, Math.PI * 2); c.fill(); L(c, 0, -.25, 0, .06); P(c, [[0, -.18], [-.2, -.4]]); P(c, [[0, -.18], [.2, -.4]]); P(c, [[0, .06], [-.15, .22], [-.15, .42]]); P(c, [[0, .06], [.15, .22], [.15, .42]]); },
  rope(c) { FR(c, -.31, .2, .08, .22, .02); FR(c, .23, .2, .08, .22, .02); c.beginPath(); c.moveTo(-.27, .2); c.bezierCurveTo(-.56, -.66, .56, -.66, .27, .2); c.stroke(); },
  box(c) { SR(c, -.36, -.08, .56, .46, 0); c.beginPath(); c.moveTo(-.36, -.08); c.lineTo(-.18, -.3); c.lineTo(.38, -.3); c.lineTo(.2, -.08); c.moveTo(.2, .38); c.lineTo(.38, .16); c.lineTo(.38, -.3); c.stroke(); },
  wallball(c) { c.beginPath(); c.arc(0, 0, .35, 0, Math.PI * 2); c.stroke(); c.beginPath(); c.moveTo(-.35, 0); c.quadraticCurveTo(0, .17, .35, 0); c.moveTo(0, -.35); c.quadraticCurveTo(-.17, 0, 0, .35); c.stroke(); },
  farmer(c) { for (const x of [-.2, .2]) { c.lineWidth = .065; L(c, x, -.15, x, .15); c.lineWidth = .045; FR(c, x - .13, -.38, .26, .2, .04); FR(c, x - .13, .18, .26, .2, .04); } },
  cable(c) { SR(c, -.42, -.46, .1, .9, .02); L(c, -.32, -.4, .12, -.4); c.beginPath(); c.arc(.12, -.32, .07, 0, Math.PI * 2); c.stroke(); L(c, .12, -.25, .12, .16); SR(c, .0, .16, .24, .13, .05); for (let i = 0; i < 4; i++) FR(c, -.4, -.05 + i * .1, .06, .06); },
  machine(c) { FR(c, -.32, .1, .36, .08); c.lineWidth = .065; L(c, -.32, .1, -.38, -.3); c.lineWidth = .045; L(c, -.26, .18, -.26, .42); L(c, -.42, .42, .44, .42); L(c, .14, -.44, .14, .42); L(c, .42, -.44, .42, .42); L(c, .28, -.44, .28, -.14); for (let i = 0; i < 6; i++) FR(c, .17, -.1 + i * .085, .22, .06); },
  pullup(c) { L(c, -.45, -.36, .45, -.36); L(c, -.38, -.36, -.38, .42); L(c, .38, -.36, .38, .42); L(c, -.14, -.36, -.14, .02); L(c, .14, -.36, .14, .02); c.beginPath(); c.arc(-.14, .11, .085, 0, Math.PI * 2); c.moveTo(.225, .11); c.arc(.14, .11, .085, 0, Math.PI * 2); c.stroke(); },
  band(c) { c.lineWidth = .06; c.beginPath(); c.ellipse(0, 0, .42, .17, -.35, 0, Math.PI * 2); c.stroke(); c.lineWidth = .045; },
  sandbag(c) { SR(c, -.38, -.15, .76, .42, .14); c.beginPath(); c.moveTo(-.24, -.15); c.quadraticCurveTo(-.15, -.38, -.05, -.15); c.moveTo(.05, -.15); c.quadraticCurveTo(.15, -.38, .24, -.15); c.stroke(); L(c, -.2, .06, .2, .06); },
};
function L(c, a, b, x, y) { c.beginPath(); c.moveTo(a, b); c.lineTo(x, y); c.stroke(); }
function P(c, pts) { c.beginPath(); c.moveTo(pts[0][0], pts[0][1]); for (const p of pts.slice(1)) c.lineTo(p[0], p[1]); c.stroke(); }
function FR(c, x, y, w, h, r = .015) { rr(c, x, y, w, h, Math.min(r, w / 2, h / 2)); c.fill(); }
function SR(c, x, y, w, h, r = .02) { rr(c, x, y, w, h, Math.max(r, .001)); c.stroke(); }
function drawIcon(ctx, key, cx, cy, size, color) {
  const f = ICONS[key] || ICONS.bw; ctx.save(); ctx.translate(cx, cy); ctx.scale(size, size);
  ctx.strokeStyle = color; ctx.fillStyle = color; ctx.lineWidth = .045; ctx.lineCap = 'round'; ctx.lineJoin = 'round'; f(ctx); ctx.restore();
}

// ---- Línea de tiempo ----
function activeBlocks(w) { return (w.blocks || []).filter(b => b.on !== false && b.items.some(i => i.on !== false)); }
function blockRounds(b) { const f = b.fmt; return f && (f.type === 'rft' || f.type === 'rounds') ? f.n : 0; }
function blockTotals(b) {
  const n = blockRounds(b); if (n < 2) return [];
  const rows = [];
  for (const i of b.items) {
    if (i.on === false || i.text || !/^\d+$/.test(i.qty)) continue;
    const q = +i.qty, per = /brazo|pierna|lado|mano/.test(i.side || '');
    const sideWord = (i.side || '').replace(/^por\s+/, '');
    rows.push({ total: q * n * (per ? 2 : 1), unit: i.unit, name: i.name, sub: per ? (q * n) + ' por ' + sideWord : '' });
  }
  return rows;
}
function mediaLen(m) { if (!m) return 0; if (m.segs && m.segs.length) return m.segs.reduce((a, s) => a + (s.to - s.from) / (s.rate || 1), 0); return m.el && m.el.duration || 0; }
function mediaTime(m, t) {
  if (m.segs && m.segs.length) { let p = t % mediaLen(m); for (const s of m.segs) { const d = (s.to - s.from) / (s.rate || 1); if (p < d) return s.from + p * (s.rate || 1); p -= d; } return m.segs[0].from; }
  const d = m.el && m.el.duration || 1; return t % d;
}
function mediaAt(m, t) {
  if (m.segs && m.segs.length) { let p = t % mediaLen(m); for (const s of m.segs) { const d = (s.to - s.from) / (s.rate || 1); if (p < d) return { el: s.el || m.el, tm: s.from + p * (s.rate || 1), crop: s.crop || m.crop }; p -= d; } const s0 = m.segs[0]; return { el: s0.el || m.el, tm: s0.from, crop: s0.crop || m.crop }; }
  return { el: m.el, tm: t % (m.el && m.el.duration || 1), crop: m.crop };
}
function sceneMedia(sc, tl) { if (sc.kind === 'ex' || sc.kind === 'exw') return sc.data.it.media || null; if (sc.kind === 'intro') return tl.w.introMedia || null; if (sc.kind === 'outro') return tl.w.outroMedia || null; return null; }
function buildTimeline(w, pace = 1, opts = {}) {
  const sc = []; const add = (kind, dur, data, group) => sc.push({ kind, dur: dur * pace, data: data || {}, group });
  if (opts.reel) {
    add('intro', w.introMedia ? Math.max(2.8, Math.min(3.6, mediaLen(w.introMedia))) / pace : 3.2, {}, 'Inicio');
    const bl = activeBlocks(w).filter(b => b.items.some(i => i.on !== false && i.media));
    bl.forEach((b, bi) => {
      const its = b.items.filter(i => i.on !== false);
      add('blockr', 2.7 + Math.max(0, its.length - 2) * .3, { b, bi, nb: bl.length, its }, b.name);
      its.forEach((it, ii) => { if (it.media) add(it.media.crop ? 'exw' : 'ex', it.media.segs ? Math.max(2, Math.min(3.4, mediaLen(it.media))) / pace : 2.8, { b, it, ii, n: its.length }, b.name); });
    });
    if (w.keys && w.keys.filter(Boolean).length) add('keys', 3.0 + Math.min(w.keys.length, 2) * .3, {}, 'Cierre');
    add('outro', w.outroMedia ? Math.max(3, Math.min(3.8, mediaLen(w.outroMedia))) / pace : 3.4, {}, 'Cierre');
    if (w.logo) add('logo', 3.6 / pace, {}, 'Cierre');
  } else {
  add('intro', 3.2, {}, 'Inicio');
  if (w.goal) add('goal', 3.6, {}, 'Inicio');
  const blocks = activeBlocks(w), eqs = [];
  for (const b of blocks) for (const i of b.items) if (i.on !== false && !eqs.includes(i.eq)) eqs.push(i.eq);
  if (eqs.length >= 2) add('gear', 2.6 + Math.min(eqs.length, 9) * .12, { eqs: eqs.slice(0, 9) }, 'Inicio');
  blocks.forEach((b, bi) => {
    const its = b.items.filter(i => i.on !== false), g = b.name;
    if (its.every(i => i.text || (!i.qty && !i.load && !i.cue))) { add('list', 2.4 + Math.min(its.length, 5) * .55, { b, bi, nb: blocks.length, its }, g); return; }
    add('block', 2.5, { b, bi, nb: blocks.length, its }, g);
    its.forEach((it, ii) => add(it.media && it.media.crop ? 'exw' : 'ex', it.media ? 3.1 : 2.7, { b, it, ii, n: its.length }, g));
    const tot = blockTotals(b); if (tot.length) add('total', 2.6, { b, rows: tot.slice(0, 5) }, g);
  });
  if (w.keys && w.keys.filter(Boolean).length) add('keys', 3.2 + Math.min(w.keys.length, 3) * .4, {}, 'Cierre');
  add('outro', 3.4, {}, 'Cierre');
  }
  let t = 0; for (const s of sc) { s.start = t; t += s.dur; }
  const groups = []; for (const s of sc) { const g = groups[groups.length - 1]; if (g && g.label === s.group) g.end = s.start + s.dur; else groups.push({ label: s.group, start: s.start, end: s.start + s.dur }); }
  return { scenes: sc, total: t, groups, w, opts };
}
function sceneAt(tl, T) { const s = tl.scenes; for (let i = s.length - 1; i >= 0; i--) if (T >= s[i].start) return s[i]; return s[0]; }

// ---- Fondo y HUD ----
let grain = null;
function makeGrain() {
  if (grain || typeof document === 'undefined') return; grain = document.createElement('canvas'); grain.width = grain.height = 256;
  const g = grain.getContext('2d'), d = g.createImageData(256, 256); let seed = 7;
  for (let i = 0; i < d.data.length; i += 4) { seed = (seed * 16807) % 2147483647; const v = seed % 255; d.data[i] = d.data[i + 1] = d.data[i + 2] = v; d.data[i + 3] = 255; }
  g.putImageData(d, 0, 0);
}
function drawBg(ctx, T, kind) {
  ctx.fillStyle = C.bg; ctx.fillRect(0, 0, VW, VH);
  const strong = kind === 'outro' || kind === 'intro';
  let g = ctx.createRadialGradient(VW * .92, VH * .1 + Math.sin(T * .35) * 60, 0, VW * .92, VH * .1, 1100);
  g.addColorStop(0, strong ? 'rgba(125,29,44,.75)' : 'rgba(125,29,44,.5)'); g.addColorStop(1, 'rgba(125,29,44,0)'); ctx.fillStyle = g; ctx.fillRect(0, 0, VW, VH);
  g = ctx.createRadialGradient(VW * .05, VH * .92, 0, VW * .05, VH * .92, 800);
  g.addColorStop(0, 'rgba(240,162,59,.13)'); g.addColorStop(1, 'rgba(240,162,59,0)'); ctx.fillStyle = g; ctx.fillRect(0, 0, VW, VH);
  ctx.fillStyle = 'rgba(240,162,59,.22)'; ctx.fillRect(46, 190, 3, 1420);
  makeGrain(); if (grain) { const f = Math.floor(T * 12); ctx.save(); ctx.globalAlpha = .045; ctx.globalCompositeOperation = 'overlay'; const p = ctx.createPattern(grain, 'repeat'); ctx.translate(-(f * 73 % 256), -(f * 131 % 256)); ctx.fillStyle = p; ctx.fillRect(0, 0, VW + 256, VH + 256); ctx.restore(); }
}
function drawHud(ctx, tl, T, sc) {
  const w = tl.w;
  ctx.fillStyle = C.amb; ctx.fillRect(MX, 84, 20, 20);
  setF(ctx, 700, 46, false); ctx.fillStyle = C.ink; ctx.textAlign = 'left'; ctx.fillText('FNF-SEP', MX + 34, 110);
  setF(ctx, 500, 26, true); ctx.fillStyle = C.dim; ctx.textAlign = 'right'; ctx.fillText('LAB' + (w.num ? ' · Nº ' + w.num : ''), VW - MX, 106); ctx.textAlign = 'left';
  // barra de progreso por bloques
  const y = 1712, x0 = MX, wd = VW - 2 * MX, gap = 10, n = tl.groups.length, tot = tl.total || 1;
  const usable = wd - gap * (n - 1); let x = x0;
  for (const g of tl.groups) {
    const gw = usable * (g.end - g.start) / tot, k = clamp((T - g.start) / (g.end - g.start));
    ctx.fillStyle = 'rgba(243,237,226,.14)'; ctx.fillRect(x, y, gw, 6);
    ctx.fillStyle = C.amb; ctx.fillRect(x, y, gw * k, 6); x += gw + gap;
  }
  setF(ctx, 500, 26, true); ctx.fillStyle = C.dim; ctx.fillText(UP(sc.group), x0, y - 22);
}

// ---- Visual del formato del bloque ----
function drawFmt(ctx, f, cx, top, wd, h, t, a) {
  if (!f) return;
  ctx.save(); ctx.globalAlpha = a;
  const amb = C.amb, dimS = 'rgba(243,237,226,.25)';
  const label = (txt, y) => { setF(ctx, 500, 30, true); ctx.fillStyle = C.dim; ctx.textAlign = 'center'; ctx.fillText(txt, cx, y); ctx.textAlign = 'left'; };
  if (f.type === 'rft' || f.type === 'rounds') {
    const n = Math.min(f.n || 1, 12), r = Math.min(58, wd / n / 2.7), sp = r * 2.7, x0 = cx - (n - 1) * sp / 2, cy = top + h * .4;
    for (let i = 0; i < n; i++) {
      const k = ap(t, .35 + i * .09, .3); ctx.beginPath(); ctx.arc(x0 + i * sp, cy, r, 0, Math.PI * 2);
      ctx.lineWidth = 4; ctx.strokeStyle = k > .5 ? amb : dimS; ctx.stroke();
      ctx.beginPath(); ctx.arc(x0 + i * sp, cy, r * k, 0, Math.PI * 2); ctx.fillStyle = amb; ctx.fill();
      setF(ctx, 700, r * .8, true); ctx.fillStyle = k > .6 ? C.bg : C.dim; ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.fillText(String(i + 1), x0 + i * sp, cy + 2); ctx.textBaseline = 'alphabetic'; ctx.textAlign = 'left';
    }
    label((f.type === 'rft' ? 'RONDAS POR TIEMPO' : 'RONDAS') + (f.cap ? ' · CAP ' + f.cap + "'" : ''), cy + r + 70);
  } else if (f.type === 'emom' || f.type === 'amrap') {
    const r = Math.min(h * .4, 170), cy = top + h * .45;
    ctx.lineWidth = 16; ctx.strokeStyle = dimS; ctx.beginPath(); ctx.arc(cx, cy, r, 0, Math.PI * 2); ctx.stroke();
    const k = ap(t, .3, 1.4);
    if (f.type === 'emom') {
      const segs = Math.max(1, Math.min(Math.round((f.min || 10) / (f.every || 1)), 40)), sa = Math.PI * 2 / segs;
      ctx.strokeStyle = amb; for (let i = 0; i < Math.floor(segs * k + .001); i++) { ctx.beginPath(); ctx.arc(cx, cy, r, -Math.PI / 2 + i * sa + .04, -Math.PI / 2 + (i + 1) * sa - .04); ctx.stroke(); }
      setF(ctx, 500, 28, true); ctx.fillStyle = C.dim; ctx.textAlign = 'center'; ctx.fillText('CADA', cx, cy - 34);
      setF(ctx, 700, 92, false); ctx.fillStyle = C.ink; ctx.fillText((f.every || 1) + "'", cx, cy + 58); ctx.textAlign = 'left';
      label(f.min ? segs + ' INTERVALOS · ' + f.min + ' MIN' : 'CADA MINUTO', cy + r + 80);
    } else {
      ctx.strokeStyle = amb; ctx.lineCap = 'round'; ctx.beginPath(); ctx.arc(cx, cy, r, -Math.PI / 2, -Math.PI / 2 + Math.PI * 2 * k); ctx.stroke(); ctx.lineCap = 'butt';
      setF(ctx, 700, 110, false); ctx.fillStyle = C.ink; ctx.textAlign = 'center'; ctx.fillText(f.min ? f.min + "'" : '∞', cx, cy + 38); ctx.textAlign = 'left';
      label('MÁXIMAS RONDAS Y REPS', cy + r + 80);
    }
  } else if (f.type === 'interval') {
    const n = Math.min(f.n || 6, 10), unit = wd / (n * (f.work + f.rest)), base = top + h * .62;
    let x = cx - wd / 2;
    for (let i = 0; i < n; i++) {
      const k = ap(t, .3 + i * .07, .3);
      ctx.fillStyle = amb; ctx.fillRect(x + 3, base - h * .5 * k, f.work * unit - 6, h * .5 * k); x += f.work * unit;
      ctx.fillStyle = dimS; ctx.fillRect(x + 3, base - h * .18 * k, f.rest * unit - 6, h * .18 * k); x += f.rest * unit;
    }
    label(f.work + '" TRABAJO · ' + f.rest + '" PAUSA' + (f.n ? ' · ×' + f.n : ''), base + 70);
  } else if (f.type === 'ladder') {
    const vals = []; const st = f.from > f.to ? -1 : 1; for (let v = f.from; v !== f.to + st && vals.length < 12; v += st) vals.push(v);
    const mx = Math.max(...vals), bw = wd / vals.length, base = top + h * .72;
    vals.forEach((v, i) => { const k = ap(t, .3 + i * .06, .3), bh = (h * .6) * v / mx * k; ctx.fillStyle = amb; ctx.fillRect(cx - wd / 2 + i * bw + 5, base - bh, bw - 10, bh); setF(ctx, 700, Math.min(34, bw * .5), true); ctx.fillStyle = C.ink; ctx.textAlign = 'center'; ctx.globalAlpha = a * k; ctx.fillText(String(v), cx - wd / 2 + i * bw + bw / 2, base - bh - 14); ctx.globalAlpha = a; ctx.textAlign = 'left'; });
    label('ESCALERA ' + f.from + ' → ' + f.to, base + 64);
  } else if (f.type === 'sets') {
    const n = Math.min(f.n, 10), bw = Math.min(130, wd / n), x0 = cx - n * bw / 2, cy = top + h * .4;
    for (let i = 0; i < n; i++) { const k = ap(t, .3 + i * .08, .3); ctx.globalAlpha = a * k; rr(ctx, x0 + i * bw + 8, cy - 70, bw - 16, 140, 14); ctx.fillStyle = amb; ctx.fill(); setF(ctx, 700, 56, false); ctx.fillStyle = C.bg; ctx.textAlign = 'center'; ctx.fillText(String(f.reps), x0 + i * bw + bw / 2, cy + 20); ctx.textAlign = 'left'; }
    ctx.globalAlpha = a; label(f.n + ' SERIES × ' + f.reps + ' REPS', cy + 140);
  } else if (f.type === 'fortime') {
    ctx.beginPath(); ctx.lineWidth = 10; ctx.strokeStyle = amb; ctx.arc(cx, top + h * .4, 95, 0, Math.PI * 2); ctx.stroke();
    const an = -Math.PI / 2 + t * 4; ctx.beginPath(); ctx.moveTo(cx, top + h * .4); ctx.lineTo(cx + Math.cos(an) * 70, top + h * .4 + Math.sin(an) * 70); ctx.stroke();
    label('POR TIEMPO' + (f.cap ? ' · CAP ' + f.cap + "'" : ''), top + h * .4 + 170);
  }
  ctx.restore();
}

// ---- Escenas ----
function txt(ctx, s, x, y, a, dy) { ctx.globalAlpha = a; ctx.fillText(s, x, y + dy); ctx.globalAlpha = 1; }
const S = {
  intro(ctx, sc, t, ex, tl) {
    const w = tl.w, A = d => ap(t, d) * ex, D = d => (1 - ap(t, d)) * 46;
    setF(ctx, 500, 32, true); ctx.fillStyle = C.amb; txt(ctx, 'ENTRENO · FNF-SEP LAB', MX, 360, A(0), D(0));
    const num = w.num || '—';
    ctx.save(); ctx.beginPath(); ctx.rect(0, 380, VW * ap(t, .08, .7), 420); ctx.clip();
    const size = fitOne(ctx, num, VW - 2 * MX, 430, 200, 700, false);
    const g = ctx.createLinearGradient(0, 420, 0, 780); g.addColorStop(0, C.amb2); g.addColorStop(1, C.amb);
    ctx.fillStyle = g; ctx.globalAlpha = ex; ctx.fillText(num, MX - 10, 780); ctx.restore(); ctx.globalAlpha = 1;
    const parts = (w.title || '').split(/\s*·\s*/).filter(Boolean);
    let y = 900;
    const lines = parts.length > 1 ? parts.slice(0, 4) : (setF(ctx, 600, 96), wrapLines(ctx, w.title || '', VW - 2 * MX).slice(0, 4));
    lines.forEach((p, i) => { const s = fitOne(ctx, UP(p), VW - 2 * MX, 96, 56, 600, false); ctx.fillStyle = C.ink; txt(ctx, UP(p), MX, y + s * .25, A(.25 + i * .12), D(.25 + i * .12)); y += s * 1.12; });
    ctx.fillStyle = C.amb; ctx.globalAlpha = ex; ctx.fillRect(MX, y + 20, (VW - 2 * MX) * ap(t, .6, .6), 4); ctx.globalAlpha = 1;
    let x = MX; const cy = y + 70;
    ctx.globalAlpha = A(.8);
    for (const [s, fill] of [[w.date, false], [w.dur ? UP(w.dur) : '', true], [UP(w.tag), false]]) if (s) { x += chip(ctx, x, cy, s, fill) + 18; }
    ctx.globalAlpha = 1;
  },
  goal(ctx, sc, t, ex, tl) {
    const A = d => ap(t, d) * ex, D = d => (1 - ap(t, d)) * 40;
    setF(ctx, 500, 32, true); ctx.fillStyle = C.amb; txt(ctx, 'ESTÍMULO BUSCADO', MX, 520, A(0), D(0));
    const r = fitWrap(ctx, tl.w.goal, VW - 2 * MX - 40, 8, 82, 52, 500, false);
    ctx.fillStyle = C.amb; ctx.globalAlpha = ex; ctx.fillRect(MX, 580, 6, (r.lines.length * r.size * 1.16) * ap(t, .1, .8)); ctx.globalAlpha = 1;
    setF(ctx, 500, r.size, false); ctx.fillStyle = C.ink;
    r.lines.forEach((l, i) => txt(ctx, l, MX + 40, 580 + r.size + i * r.size * 1.16, A(.15 + i * .1), D(.15 + i * .1)));
  },
  gear(ctx, sc, t, ex) {
    const A = d => ap(t, d) * ex, D = d => (1 - ap(t, d)) * 40, eqs = sc.data.eqs;
    setF(ctx, 500, 32, true); ctx.fillStyle = C.amb; txt(ctx, 'MATERIAL · ' + eqs.length + (eqs.length === 1 ? ' ELEMENTO' : ' ELEMENTOS'), MX, 380, A(0), D(0));
    setF(ctx, 700, 120, false); ctx.fillStyle = C.ink; txt(ctx, 'QUÉ NECESITAS', MX, 510, A(.08), D(.08));
    const cols = eqs.length > 4 ? 3 : 2, gap = 24, tw = (VW - 2 * MX - gap * (cols - 1)) / cols, th = cols === 3 ? 290 : 330;
    eqs.forEach((e, i) => {
      const k = ap(t, .25 + i * .08, .4), x = MX + (i % cols) * (tw + gap), y = 580 + Math.floor(i / cols) * (th + gap);
      ctx.save(); ctx.globalAlpha = k * ex; ctx.translate(x + tw / 2, y + th / 2); ctx.scale(.9 + .1 * k, .9 + .1 * k); ctx.translate(-(x + tw / 2), -(y + th / 2));
      rr(ctx, x, y, tw, th, 28); ctx.fillStyle = C.card; ctx.fill(); ctx.strokeStyle = C.line; ctx.lineWidth = 2; ctx.stroke();
      drawIcon(ctx, e, x + tw / 2, y + th * .42, th * .48, C.amb);
      const lab = UP((EQ[e] || EQ.bw)[0]); const s = fitOne(ctx, lab, tw - 30, 40, 24, 500, false); ctx.fillStyle = C.ink; ctx.textAlign = 'center'; ctx.fillText(lab, x + tw / 2, y + th - 32); ctx.textAlign = 'left';
      ctx.restore();
    });
  },
  block(ctx, sc, t, ex) {
    const { b, bi, nb, its } = sc.data, A = d => ap(t, d) * ex, D = d => (1 - ap(t, d)) * 50;
    setF(ctx, 500, 30, true); ctx.fillStyle = C.dim; txt(ctx, 'BLOQUE ' + (bi + 1) + ' / ' + nb + ' · ' + its.length + (its.length === 1 ? ' EJERCICIO' : ' EJERCICIOS'), MX, 430, A(.25), D(.25));
    const r = fitWrap(ctx, UP(b.name), VW - 2 * MX, 2, 170, 90, 700, false);
    setF(ctx, 700, r.size, false); ctx.fillStyle = C.ink;
    let y = 440 + r.size; r.lines.forEach((l, i) => { txt(ctx, l, MX, y, A(.3 + i * .08), D(.3 + i * .08)); y += r.size * 1.02; });
    if (b.fmtText) { const s = fitOne(ctx, UP(b.fmtText), VW - 2 * MX, 130, 70, 700, false); ctx.fillStyle = C.amb; txt(ctx, UP(b.fmtText), MX, y + s * .78, A(.45), D(.45)); y += s * 1.1; }
    drawFmt(ctx, b.fmt, VW / 2, y + 30, VW - 2 * MX - 60, 330, t, ex);
    if (b.note) { const n = fitWrap(ctx, b.note, VW - 2 * MX, 3, 34, 26, 500, true); setF(ctx, 500, n.size, true); ctx.fillStyle = C.dim; n.lines.forEach((l, i) => txt(ctx, l, MX, 1440 + i * n.size * 1.4, A(.8), 0)); }
    // barrido de transición
    const k = clamp(t / .55); if (k < 1) { const x = -VW * .6 + k * VW * 2.2; ctx.fillStyle = C.amb; ctx.beginPath(); ctx.moveTo(x, 0); ctx.lineTo(x + 260, 0); ctx.lineTo(x + 60, VH); ctx.lineTo(x - 200, VH); ctx.fill(); ctx.fillStyle = C.bur; ctx.beginPath(); ctx.moveTo(x - 220, 0); ctx.lineTo(x, 0); ctx.lineTo(x - 200, VH); ctx.lineTo(x - 420, VH); ctx.fill(); }
  },
  list(ctx, sc, t, ex) {
    const { b, its } = sc.data, A = d => ap(t, d) * ex, D = d => (1 - ap(t, d)) * 40;
    setF(ctx, 500, 30, true); ctx.fillStyle = C.amb; txt(ctx, UP(b.fmtText || 'BLOQUE ' + (sc.data.bi + 1)), MX, 400, A(.2), D(.2));
    const r = fitWrap(ctx, UP(b.name), VW - 2 * MX, 2, 150, 80, 700, false); setF(ctx, 700, r.size, false); ctx.fillStyle = C.ink;
    let y = 400 + r.size * 1.05; r.lines.forEach((l, i) => { txt(ctx, l, MX, y, A(.25), D(.25)); y += r.size; });
    y += 50;
    its.slice(0, 5).forEach((it, i) => {
      const a = A(.45 + i * .18), tx = (it.text || [it.qty && it.qty + (it.unit ? ' ' + it.unit : ''), it.name, it.load].filter(Boolean).join(' · '));
      ctx.globalAlpha = a; rr(ctx, MX, y, 120, 120, 24); ctx.fillStyle = C.card; ctx.fill(); ctx.strokeStyle = C.line; ctx.lineWidth = 2; ctx.stroke();
      drawIcon(ctx, it.eq, MX + 60, y + 60, 84, C.amb); ctx.globalAlpha = 1;
      const w2 = fitWrap(ctx, tx, VW - 2 * MX - 160, 3, 56, 40, 500, false); setF(ctx, 500, w2.size, false); ctx.fillStyle = C.ink;
      w2.lines.forEach((l, j) => txt(ctx, l, MX + 156, y + w2.size * .95 + j * w2.size * 1.15, a, D(.45 + i * .18)));
      y += Math.max(150, w2.lines.length * w2.size * 1.15 + 40);
    });
    if (b.note) { const n = fitWrap(ctx, b.note, VW - 2 * MX, 3, 32, 26, 500, true); setF(ctx, 500, n.size, true); ctx.fillStyle = C.dim; n.lines.forEach((l, i) => txt(ctx, l, MX, Math.min(y + 30, 1500) + i * n.size * 1.4, A(.9), 0)); }
    const k = clamp(t / .55); if (k < 1) { const x = -VW * .6 + k * VW * 2.2; ctx.fillStyle = C.amb; ctx.beginPath(); ctx.moveTo(x, 0); ctx.lineTo(x + 260, 0); ctx.lineTo(x + 60, VH); ctx.lineTo(x - 200, VH); ctx.fill(); }
  },
  ex(ctx, sc, t, ex, tl, T) {
    const { b, it, ii, n } = sc.data, A = d => ap(t, d) * ex, D = d => (1 - ap(t, d)) * 46;
    setF(ctx, 500, 28, true); ctx.fillStyle = C.dim;
    txt(ctx, UP(b.name) + (b.fmtText ? ' · ' + UP(b.fmtText) : ''), MX, 214, A(0), 0);
    ctx.textAlign = 'right'; ctx.fillStyle = C.amb; txt(ctx, (ii + 1) + ' / ' + n, VW - MX, 214, A(0), 0); ctx.textAlign = 'left';
    // caja de medio
    const bx = MX, by = 246, bw = VW - 2 * MX, bh = 640, km = ap(t, 0, .5);
    ctx.save(); ctx.globalAlpha = km * ex; rr(ctx, bx, by, bw, bh, 36); ctx.clip();
    const m = it.media && it.media.el;
    if (m && (m.videoWidth || m.naturalWidth)) {
      const sw = m.videoWidth || m.naturalWidth, sh = m.videoHeight || m.naturalHeight, s = Math.max(bw / sw, bh / sh) * (1.06 - .06 * km), dw = sw * s, dh = sh * s;
      ctx.drawImage(m, bx + (bw - dw) / 2, by + (bh - dh) / 2, dw, dh);
      const g = ctx.createLinearGradient(0, by + bh * .55, 0, by + bh); g.addColorStop(0, 'rgba(8,9,11,0)'); g.addColorStop(1, 'rgba(8,9,11,.75)'); ctx.fillStyle = g; ctx.fillRect(bx, by, bw, bh);
    } else {
      const g = ctx.createRadialGradient(bx + bw / 2, by + bh * .48, 0, bx + bw / 2, by + bh * .48, bh * .7); g.addColorStop(0, 'rgba(125,29,44,.55)'); g.addColorStop(1, 'rgba(243,237,226,.03)');
      ctx.fillStyle = g; ctx.fillRect(bx, by, bw, bh);
      ctx.strokeStyle = 'rgba(243,237,226,.05)'; ctx.lineWidth = 2; for (let gx = bx + 60; gx < bx + bw; gx += 80) { ctx.beginPath(); ctx.moveTo(gx, by); ctx.lineTo(gx, by + bh); ctx.stroke(); }
      drawIcon(ctx, it.eq, bx + bw / 2, by + bh * .47 + Math.sin(T * 2.6) * 10, 400 * (.92 + .08 * km), C.amb);
    }
    ctx.restore();
    ctx.save(); ctx.globalAlpha = km * ex; rr(ctx, bx, by, bw, bh, 36); ctx.strokeStyle = C.line; ctx.lineWidth = 2; ctx.stroke(); ctx.restore();
    setF(ctx, 500, 26, true); ctx.fillStyle = C.ink; txt(ctx, UP((EQ[it.eq] || EQ.bw)[0]), bx + 34, by + bh - 34, A(.2) * .8, 0);
    // cantidad
    let y = 960;
    if (it.qty) {
      let q = it.qty; if (/^\d+$/.test(q) && +q >= 5) q = String(Math.round(+q * ap(t, .15, .7)));
      const s = fitOne(ctx, q, 640, 250, 140, 700, false); ctx.fillStyle = C.amb; txt(ctx, q, MX - 6, y + s * .8, A(.12), D(.12));
      const qw = ctx.measureText(q).width;
      if (it.unit) { setF(ctx, 600, 96, false); ctx.fillStyle = C.ink; txt(ctx, UP(it.unit), MX + qw + 20, y + s * .8, A(.2), D(.2)); }
      if (it.side) { setF(ctx, 500, 30, true); ctx.fillStyle = C.amb; txt(ctx, UP(it.side), MX + qw + 24, y + s * .8 - (it.unit ? 110 : 0), A(.25), D(.25)); }
      y += s * .8 + 30;
    } else y += 20;
    const nm = fitWrap(ctx, UP(it.name || it.text), VW - 2 * MX, it.qty ? 2 : 3, it.qty ? 88 : 104, 54, 600, false);
    setF(ctx, 600, nm.size, false); ctx.fillStyle = C.ink;
    nm.lines.forEach((l, i) => { y += nm.size * 1.02; txt(ctx, l, MX, y, A(.22 + i * .06), D(.22 + i * .06)); });
    y += 34;
    const chips = []; if (it.load) chips.push([UP(it.load), true]); if (it.side && !it.qty) chips.push([UP(it.side), false]); if (it.rpe) chips.push([UP(it.rpe), false]);
    if (blockRounds(b) > 1) chips.push(['× ' + blockRounds(b) + ' RONDAS', false]);
    let x = MX; ctx.globalAlpha = A(.35);
    for (const [c2, f] of chips) { const cw = chip(ctx, x, y, c2, f, 32); x += cw + 16; }
    ctx.globalAlpha = 1; if (chips.length) y += 32 * 1.9 + 34;
    if (it.cue) {
      const cr = fitWrap(ctx, it.cue, VW - 2 * MX - 40, 3, 36, 26, 500, true);
      ctx.fillStyle = C.amb; ctx.globalAlpha = A(.5); ctx.fillRect(MX, y, 6, cr.lines.length * cr.size * 1.4 - 6); ctx.globalAlpha = 1;
      setF(ctx, 500, cr.size, true); ctx.fillStyle = C.ink; cr.lines.forEach((l, i) => txt(ctx, l, MX + 28, y + cr.size * .95 + i * cr.size * 1.4, A(.5 + i * .06), D(.5)));
    }
  },
  total(ctx, sc, t, ex) {
    const { b, rows } = sc.data, A = d => ap(t, d) * ex, D = d => (1 - ap(t, d)) * 40;
    setF(ctx, 500, 32, true); ctx.fillStyle = C.amb; txt(ctx, 'VOLUMEN DEL BLOQUE · ' + UP(b.fmtText), MX, 430, A(0), D(0));
    const s = fitOne(ctx, UP(b.name), VW - 2 * MX, 120, 70, 700, false); ctx.fillStyle = C.ink; txt(ctx, UP(b.name), MX, 430 + s * 1.05, A(.08), D(.08));
    let y = 640;
    rows.forEach((r, i) => {
      const k = ap(t, .25 + i * .14, .8), v = String(Math.round(r.total * k)), a = A(.2 + i * .14);
      setF(ctx, 700, 112, false); ctx.fillStyle = C.amb; ctx.textAlign = 'right'; txt(ctx, v, MX + 330, y + 100, a, 0); ctx.textAlign = 'left';
      if (r.unit) { setF(ctx, 600, 44, false); ctx.fillStyle = C.amb; txt(ctx, UP(r.unit), MX + 342, y + 100, a, 0); }
      const nx = MX + 430, nr = fitWrap(ctx, UP(r.name), VW - MX - nx, 2, 50, 34, 500, false); setF(ctx, 500, nr.size, false); ctx.fillStyle = C.ink;
      nr.lines.forEach((l, j) => txt(ctx, l, nx, y + 58 + j * nr.size * 1.08, a, 0));
      if (r.sub) { setF(ctx, 500, 26, true); ctx.fillStyle = C.dim; txt(ctx, UP(r.sub), nx, y + 58 + nr.lines.length * nr.size * 1.08 + 10, a, 0); }
      ctx.fillStyle = C.line; ctx.globalAlpha = a; ctx.fillRect(MX, y + 150, VW - 2 * MX, 2); ctx.globalAlpha = 1;
      y += 172;
    });
  },
  keys(ctx, sc, t, ex, tl) {
    const A = d => ap(t, d) * ex, D = d => (1 - ap(t, d)) * 40, keys = tl.w.keys.filter(Boolean).slice(0, 3);
    setF(ctx, 500, 32, true); ctx.fillStyle = C.amb; txt(ctx, 'CLAVES DE EJECUCIÓN', MX, 440, A(0), D(0));
    let y = 520;
    keys.forEach((k, i) => {
      const a = A(.2 + i * .25); setF(ctx, 700, 110, false); ctx.fillStyle = C.amb; txt(ctx, String(i + 1), MX, y + 100, a, D(.2 + i * .25));
      const r = fitWrap(ctx, k, VW - 2 * MX - 110, 4, 60, 40, 500, false); setF(ctx, 500, r.size, false); ctx.fillStyle = C.ink;
      r.lines.forEach((l, j) => txt(ctx, l, MX + 110, y + r.size * 1.05 + j * r.size * 1.18, a, D(.2 + i * .25)));
      y += Math.max(160, r.lines.length * r.size * 1.18 + 60);
    });
  },
  outro(ctx, sc, t, ex, tl) {
    const w = tl.w, A = d => ap(t, d), D = d => (1 - ap(t, d)) * 46;
    const r = fitWrap(ctx, w.cta || 'Registra cargas, esfuerzo y sensaciones en', VW - 2 * MX, 3, 80, 52, 500, false);
    setF(ctx, 500, r.size, false); ctx.fillStyle = C.ink;
    let y = 560; r.lines.forEach((l, i) => { txt(ctx, l, MX, y, A(.05 + i * .08), D(.05 + i * .08)); y += r.size * 1.15; });
    const s = fitOne(ctx, 'FNF-SEP LAB', VW - 2 * MX, 190, 100, 700, false); ctx.fillStyle = C.amb; txt(ctx, 'FNF-SEP LAB', MX - 6, y + s * .85, A(.3), D(.3));
    y += s + 40; ctx.fillStyle = C.amb; ctx.fillRect(MX, y, (VW - 2 * MX) * ap(t, .5, .7), 4);
    setF(ctx, 500, 36, true); ctx.fillStyle = C.ink; txt(ctx, 'La fatiga no se gestiona.', MX, y + 90, A(.75), D(.75)); ctx.fillStyle = C.amb; txt(ctx, 'Se diseña.', MX, y + 145, A(.95), D(.95));
    if (w.num) { setF(ctx, 500, 28, true); ctx.fillStyle = C.dim; txt(ctx, 'ENTRENO Nº ' + w.num + (w.date ? ' · ' + w.date : ''), MX, y + 240, A(1.1), 0); }
  },
};
// ---- Modo clip: ventana de vídeo + panel de datos ----
const WY = 232, TXW = 820;
function drawFull(ctx, m, t, dur, light) {
  const a = mediaAt(m, t), el = a.el, sw = el.videoWidth || el.naturalWidth, sh = el.videoHeight || el.naturalHeight;
  if (sw) { const z = 1 + .04 * clamp(t / Math.max(dur, .1)), s = Math.max(VW / sw, VH / sh) * z, dw = sw * s, dh = sh * s; ctx.drawImage(el, (VW - dw) / 2 + (m.fx || 0) * (dw - VW) / 2, (VH - dh) / 2, dw, dh); }
  if (light) {
    let g = ctx.createLinearGradient(0, 0, 0, 380); g.addColorStop(0, 'rgba(8,9,11,.75)'); g.addColorStop(1, 'rgba(8,9,11,0)'); ctx.fillStyle = g; ctx.fillRect(0, 0, VW, 380);
    g = ctx.createLinearGradient(0, 820, 0, VH); g.addColorStop(0, 'rgba(8,9,11,0)'); g.addColorStop(.5, 'rgba(8,9,11,.6)'); g.addColorStop(1, 'rgba(8,9,11,.9)'); ctx.fillStyle = g; ctx.fillRect(0, 820, VW, VH - 820);
    g = ctx.createRadialGradient(VW / 2, VH * .45, VH * .3, VW / 2, VH * .45, VH * .75); g.addColorStop(0, 'rgba(8,9,11,0)'); g.addColorStop(1, 'rgba(8,9,11,.5)'); ctx.fillStyle = g; ctx.fillRect(0, 0, VW, VH);
    return 0;
  }
  let g = ctx.createLinearGradient(0, 0, 0, 420); g.addColorStop(0, 'rgba(8,9,11,.8)'); g.addColorStop(1, 'rgba(8,9,11,0)'); ctx.fillStyle = g; ctx.fillRect(0, 0, VW, 420);
  g = ctx.createLinearGradient(0, 900, 0, 1500); g.addColorStop(0, 'rgba(8,9,11,0)'); g.addColorStop(.55, 'rgba(8,9,11,.78)'); g.addColorStop(1, 'rgba(8,9,11,.93)'); ctx.fillStyle = g; ctx.fillRect(0, 900, VW, 600);
  ctx.fillStyle = 'rgba(8,9,11,.93)'; ctx.fillRect(0, 1500, VW, VH - 1500);
  return 1110;
}
function drawMedia(ctx, m, t, dur, tl) { return tl.opts && tl.opts.full ? drawFull(ctx, m, t, dur) : drawWin(ctx, m, t, dur); }
function winBox(m, c) { c = c || m.crop || { x: 0, y: 0, w: m.el.videoWidth || VW, h: m.el.videoHeight || VH }; return { c, y: WY, h: Math.round(c.h * VW / c.w) }; }
function drawWin(ctx, m, t, dur) {
  const a = mediaAt(m, t), { c, y, h } = winBox(m, a.crop), z = 1 + .04 * clamp(t / Math.max(dur, .1)), dw = VW * z, dh = h * z;
  ctx.save(); ctx.beginPath(); ctx.rect(0, y, VW, h); ctx.clip();
  if (a.el.videoWidth || a.el.naturalWidth) ctx.drawImage(a.el, c.x, c.y, c.w, c.h, (VW - dw) / 2, y + (h - dh) / 2, dw, dh);
  let g = ctx.createLinearGradient(0, y, 0, y + 140); g.addColorStop(0, 'rgba(8,9,11,.7)'); g.addColorStop(1, 'rgba(8,9,11,0)'); ctx.fillStyle = g; ctx.fillRect(0, y, VW, 140);
  g = ctx.createLinearGradient(0, y + h - 300, 0, y + h); g.addColorStop(0, 'rgba(8,9,11,0)'); g.addColorStop(1, 'rgba(8,9,11,.92)'); ctx.fillStyle = g; ctx.fillRect(0, y + h - 300, VW, 300);
  g = ctx.createRadialGradient(VW / 2, y + h / 2, h * .35, VW / 2, y + h / 2, h * .95); g.addColorStop(0, 'rgba(8,9,11,0)'); g.addColorStop(1, 'rgba(8,9,11,.45)'); ctx.fillStyle = g; ctx.fillRect(0, y, VW, h);
  ctx.restore();
  return y + h;
}
function winAccent(ctx, y, t) { ctx.fillStyle = 'rgba(240,162,59,.35)'; ctx.fillRect(0, y, VW, 2); ctx.fillStyle = C.amb; ctx.fillRect(MX, y - 2, 150 * ap(t, .05, .5), 6); }
const TY0 = .16;
function typeDur(n, per = .02) { return Math.min(.55, Math.max(.18, n * per)); }
function typeProg(t, t0, d) { return clamp((t - t0) / d); }
Object.assign(S, {
  exw(ctx, sc, t, ex, tl, T) {
    const { b, it, ii, n } = sc.data, A = d => ap(t, d) * ex, D = d => (1 - ap(t, d)) * 40;
    const y0 = drawMedia(ctx, it.media, t, sc.dur, tl); winAccent(ctx, y0, t);
    setF(ctx, 500, 28, true); ctx.fillStyle = C.amb; txt(ctx, UP(b.name) + (b.fmtText ? ' · ' + UP(b.fmtText) : ''), MX, 196, A(0), 0);
    ctx.textAlign = 'right'; ctx.fillStyle = C.ink; txt(ctx, (ii + 1) + ' / ' + n, VW - MX, 196, A(0), 0); ctx.textAlign = 'left';
    let y = y0 + 34;
    if (it.qty) {
      let q = it.qty; if (/^\d+$/.test(q) && +q >= 5) q = String(Math.round(+q * ap(t, .1, .6)));
      const s2 = fitOne(ctx, q, 520, 190, 120, 700, false); ctx.fillStyle = C.amb; txt(ctx, q, MX - 6, y + s2 * .8, A(.08), D(.08));
      const qw = ctx.measureText(q).width;
      if (it.unit) { setF(ctx, 600, 78, false); ctx.fillStyle = C.ink; txt(ctx, UP(it.unit), MX + qw + 18, y + s2 * .8, A(.14), D(.14)); }
      if (it.side) { setF(ctx, 500, 28, true); ctx.fillStyle = C.amb; txt(ctx, UP(it.side), MX + qw + 22, y + s2 * .8 - (it.unit ? 86 : 0), A(.18), D(.18)); }
      y += s2 * .8 + 14;
    }
    const nm = fitWrap(ctx, UP(it.name || it.text), TXW, 2, it.qty ? 76 : 96, 50, 600, false);
    setF(ctx, 600, nm.size, false); ctx.fillStyle = C.ink;
    // máquina de escribir: el nombre se teclea letra a letra con cursor
    const tot = nm.lines.reduce((a, l) => a + l.length, 0), pr = typeProg(t, TY0, typeDur(tot)); let left = Math.floor(tot * pr), cur = null;
    nm.lines.forEach((l, i) => { y += nm.size * 1.02; const sub = l.slice(0, Math.max(0, left)); left -= l.length; ctx.globalAlpha = ex; ctx.fillText(sub, MX, y); ctx.globalAlpha = 1; if (sub.length && sub.length <= l.length && (left < 0 || i === nm.lines.length - 1)) { if (!cur) cur = { x: MX + ctx.measureText(sub).width + 6, y }; } });
    if (cur && pr < 1) { ctx.fillStyle = C.amb; ctx.fillRect(cur.x, cur.y - nm.size * .72, nm.size * .32, nm.size * .78); }
    y += 28;
    const chips = []; if (it.load) chips.push([UP(it.load), true]); if (it.side && !it.qty) chips.push([UP(it.side), false]); if (it.rpe) chips.push([UP(it.rpe), false]);
    if (blockRounds(b) > 1) chips.push(['× ' + blockRounds(b) + ' RONDAS', false]);
    let x = MX; ctx.globalAlpha = A(.28); for (const [c2, f] of chips) { x += chip(ctx, x, y, c2, f, 30) + 14; } ctx.globalAlpha = 1;
    if (chips.length) y += 30 * 1.9 + 26;
    if (it.cue) {
      const cr = fitWrap(ctx, it.cue, TXW - 30, 2, 32, 24, 500, true);
      const c0 = TY0 + typeDur(tot) + .08, ctot = cr.lines.reduce((a, l) => a + l.length, 0), cp = typeProg(t, c0, typeDur(ctot, .014)); let cl = Math.floor(ctot * cp);
      ctx.fillStyle = C.amb; ctx.globalAlpha = A(c0 - .1); ctx.fillRect(MX, y, 5, cr.lines.length * cr.size * 1.4 - 6); ctx.globalAlpha = 1;
      setF(ctx, 500, cr.size, true); ctx.fillStyle = C.ink; cr.lines.forEach((l, i) => { const sub = l.slice(0, Math.max(0, cl)); cl -= l.length; ctx.globalAlpha = ex; ctx.fillText(sub, MX + 24, y + cr.size * .95 + i * cr.size * 1.4); ctx.globalAlpha = 1; });
    }
  },
  blockr(ctx, sc, t, ex) {
    const { b, bi, nb, its } = sc.data, A = d => ap(t, d) * ex, D = d => (1 - ap(t, d)) * 40;
    setF(ctx, 500, 30, true); ctx.fillStyle = C.dim; txt(ctx, (bi + 1) + ' / ' + nb + ' · ' + its.length + ' EJERCICIOS', MX, 400, A(.25), D(.25));
    const r = fitWrap(ctx, UP(b.name), TXW + 60, 2, 150, 84, 700, false); setF(ctx, 700, r.size, false); ctx.fillStyle = C.ink;
    let y = 410 + r.size; r.lines.forEach((l, i) => { txt(ctx, l, MX, y, A(.3 + i * .06), D(.3 + i * .06)); y += r.size * 1.0; });
    if (b.fmtText) {
      const s2 = fitOne(ctx, UP(b.fmtText), 600, 104, 60, 700, false); ctx.fillStyle = C.amb; txt(ctx, UP(b.fmtText), MX, y + s2 * .62, A(.4), D(.4));
      const fw = ctx.measureText(UP(b.fmtText)).width, n = Math.min(blockRounds(b), 10);
      const sp = n > 1 ? Math.min(58, (VW - MX - fw - 54 - 22) / (n - 1)) : 58, rr = Math.min(20, sp * .4); // que los puntos no se salgan con 10 rondas
      for (let i = 0; i < n; i++) { const k = ap(t, .55 + i * .08, .25), cx2 = MX + fw + 54 + i * sp, cy2 = y + s2 * .62 - s2 * .32; ctx.globalAlpha = ex; ctx.beginPath(); ctx.arc(cx2, cy2, rr, 0, Math.PI * 2); ctx.lineWidth = 3; ctx.strokeStyle = k > .5 ? C.amb : 'rgba(243,237,226,.25)'; ctx.stroke(); ctx.beginPath(); ctx.arc(cx2, cy2, rr * k, 0, Math.PI * 2); ctx.fillStyle = C.amb; ctx.fill(); ctx.globalAlpha = 1; }
      y += s2 * .9;
    }
    y += 56;
    const kz = its.length > 6 ? Math.max(.75, 6 / its.length) : 1;   // más de 6 ejercicios: filas más juntas, sin cortar la lista
    its.slice(0, 8).forEach((it, i) => {
      const a = A(.55 + i * .12), d = D(.55 + i * .12), q = it.qty ? it.qty + (it.unit ? ' ' + it.unit : '') : '—';
      ctx.fillStyle = C.line; ctx.globalAlpha = a; ctx.fillRect(MX, y, TXW + 60, 2); ctx.globalAlpha = 1;
      setF(ctx, 700, Math.round(44 * kz), true); ctx.fillStyle = C.amb; txt(ctx, UP(q), MX, y + 66 * kz, a, d);
      const nr = fitOne(ctx, UP(it.name || it.text), TXW - 150, Math.round(54 * kz), 32, 500, false); ctx.fillStyle = C.ink; txt(ctx, UP(it.name || it.text), MX + 210, y + 66 * kz, a, d);
      const sub = [it.load, it.side, it.cue].filter(Boolean).join(' · ');
      if (sub) { const ss = fitOne(ctx, sub, TXW - 150, Math.round(28 * Math.max(kz, .9)), 20, 500, true); ctx.fillStyle = C.dim; txt(ctx, sub, MX + 210, y + 108 * kz, a, d); }
      y += (sub ? 136 : 100) * kz;
    });
    const k = clamp(t / .5); if (k < 1) { const x = -VW * .6 + k * VW * 2.2; ctx.fillStyle = C.amb; ctx.beginPath(); ctx.moveTo(x, 0); ctx.lineTo(x + 260, 0); ctx.lineTo(x + 60, VH); ctx.lineTo(x - 200, VH); ctx.fill(); ctx.fillStyle = C.bur; ctx.beginPath(); ctx.moveTo(x - 220, 0); ctx.lineTo(x, 0); ctx.lineTo(x - 200, VH); ctx.lineTo(x - 420, VH); ctx.fill(); }
  },
});
const introPlain = S.intro, outroPlain = S.outro;
function introMontage(ctx, sc, t, ex, tl) {
  const w = tl.w, m = w.introMedia, t0 = w.introTitleAt || sc.dur * .5, u = t - t0;
  drawFull(ctx, m, t, sc.dur, true);
  setF(ctx, 500, 28, true); ctx.fillStyle = C.amb; txt(ctx, 'FNF-SEP LAB', MX, 196, ap(t, 0) * ex, 0);
  if (u < 0) return;
  const k = eo(clamp(u / .22)), sh = Math.exp(-u * 7), dx = Math.sin(u * 90) * 12 * sh, dy = Math.cos(u * 70) * 9 * sh;
  ctx.save(); ctx.translate(VW / 2 + dx, 1150 + dy); const sc2 = 1.3 - .3 * k; ctx.scale(sc2, sc2); ctx.translate(-VW / 2, -1150); ctx.globalAlpha = clamp(u / .12) * ex;
  const lab = (w.introLabel || 'ENTRENO').toLocaleUpperCase('es');
  const s1 = fitOne(ctx, lab, VW - 2 * MX, 150, 90, 700, false); ctx.fillStyle = C.ink; ctx.fillText(lab, MX, 1010);
  const num = w.num || ''; const s2 = fitOne(ctx, num, VW - 2 * MX, 400, 200, 700, false);
  const g = ctx.createLinearGradient(0, 1050, 0, 1380); g.addColorStop(0, C.amb2); g.addColorStop(1, C.amb); ctx.fillStyle = g; ctx.fillText(num, MX - 14, 1370);
  ctx.restore();
  if (u < .2) { ctx.fillStyle = 'rgba(255,236,200,' + (.4 * (1 - u / .2)).toFixed(3) + ')'; ctx.fillRect(0, 0, VW, VH); }
  let x = MX; const y = 1420; ctx.globalAlpha = ap(u, .25) * ex;
  for (const [s4, fill] of [[w.date, false], [w.dur ? UP(w.dur) : '', true], [UP(w.tag), false]]) if (s4) x += chip(ctx, x, y, s4, fill, 30) + 14;
  ctx.globalAlpha = 1;
}
S.intro = function (ctx, sc, t, ex, tl, T) {
  const m = tl.w.introMedia; if (!m) return introPlain(ctx, sc, t, ex, tl, T);
  if (tl.w.introStyle === 'montage') return introMontage(ctx, sc, t, ex, tl);
  const w = tl.w, A = d => ap(t, d) * ex, D = d => (1 - ap(t, d)) * 40;
  const y0 = drawMedia(ctx, m, t, sc.dur, tl); winAccent(ctx, y0, t);
  setF(ctx, 500, 28, true); ctx.fillStyle = C.amb; txt(ctx, 'ENTRENO · FNF-SEP LAB', MX, 196, A(0), 0);
  ctx.save(); ctx.beginPath(); ctx.rect(0, 0, VW * ap(t, .1, .6), y0); ctx.clip();
  const s2 = fitOne(ctx, w.num || '', 700, 300, 160, 700, false); const g = ctx.createLinearGradient(0, y0 - 260, 0, y0); g.addColorStop(0, C.amb2); g.addColorStop(1, C.amb);
  ctx.fillStyle = g; ctx.globalAlpha = ex; ctx.fillText(w.num || '', MX - 10, y0 - 26); ctx.restore(); ctx.globalAlpha = 1;
  const parts = (w.title || '').split(/\s*·\s*/).filter(Boolean).slice(0, 3);
  let y = y0 + 40;
  parts.forEach((p, i) => { const s3 = fitOne(ctx, UP(p), TXW, 74, 46, 600, false); y += s3 * 1.08; ctx.fillStyle = C.ink; txt(ctx, UP(p), MX, y, A(.3 + i * .1), D(.3 + i * .1)); });
  let x = MX; y += 34; ctx.globalAlpha = A(.7);
  for (const [s4, fill] of [[w.date, false], [w.dur ? UP(w.dur) : '', true], [UP(w.tag), false]]) if (s4) x += chip(ctx, x, y, s4, fill, 28) + 14;
  ctx.globalAlpha = 1;
};
S.outro = function (ctx, sc, t, ex, tl, T) {
  const m = tl.w.outroMedia; if (!m) return outroPlain(ctx, sc, t, ex, tl, T);
  const w = tl.w, A = d => ap(t, d), D = d => (1 - ap(t, d)) * 40;
  const y0 = drawMedia(ctx, m, t, sc.dur, tl); winAccent(ctx, y0, t);
  setF(ctx, 500, 28, true); ctx.fillStyle = C.amb; txt(ctx, 'ENTRENO Nº ' + (w.num || '') + (w.date ? ' · ' + w.date : ''), MX, 196, A(0), 0);
  const r = fitWrap(ctx, w.cta || 'Registra cargas, esfuerzo y sensaciones en', TXW, 2, 54, 40, 500, false); setF(ctx, 500, r.size, false); ctx.fillStyle = C.ink;
  let y = y0 + 30; r.lines.forEach((l, i) => { y += r.size * 1.12; txt(ctx, l, MX, y, A(.1 + i * .08), D(.1 + i * .08)); });
  const s2 = fitOne(ctx, 'FNF-SEP LAB', TXW, 130, 80, 700, false); y += s2 * .95; ctx.fillStyle = C.amb; txt(ctx, 'FNF-SEP LAB', MX - 4, y, A(.3), D(.3));
  y += 34; ctx.fillStyle = C.amb; ctx.fillRect(MX, y, TXW * ap(t, .5, .6), 3);
  if (!w.logo) { setF(ctx, 500, 34, true); ctx.fillStyle = C.ink; txt(ctx, 'La fatiga no se gestiona.', MX, y + 64, A(.7), D(.7)); ctx.fillStyle = C.amb; txt(ctx, 'Se diseña.', MX, y + 114, A(.9), D(.9)); }

};
// ---- Rótulo dorado metalizado con contorno pizarra ----
let goldCan = null, brushCan = null;
function goldText(ctx, text, cx, base, size, t) {
  setF(ctx, 700, size, false); ctx.textAlign = 'center'; ctx.lineJoin = 'round';
  ctx.save(); ctx.shadowColor = 'rgba(0,0,0,.85)'; ctx.shadowBlur = 30; ctx.shadowOffsetY = 12;
  ctx.lineWidth = size * .13; ctx.strokeStyle = '#1b1e23'; ctx.strokeText(text, cx, base); ctx.restore();
  ctx.lineWidth = size * .085; ctx.strokeStyle = '#2c3038'; ctx.strokeText(text, cx, base);
  ctx.lineWidth = size * .045; ctx.strokeStyle = '#050505'; ctx.strokeText(text, cx, base);
  const W = VW, H = Math.ceil(size * 1.5), top = base - size * 1.05;
  if (!goldCan) { goldCan = document.createElement('canvas'); goldCan.width = W; goldCan.height = H; }
  if (!brushCan) { brushCan = document.createElement('canvas'); brushCan.width = W; brushCan.height = H; const b = brushCan.getContext('2d'); let sd = 11; const rnd = () => (sd = (sd * 16807) % 2147483647) / 2147483647; for (let i = 0; i < 600; i++) { const y = rnd() * H, a = rnd() * .1; b.fillStyle = rnd() > .5 ? 'rgba(255,248,220,' + a + ')' : 'rgba(40,24,4,' + a + ')'; b.fillRect(rnd() * W * .2, y, W * (.3 + rnd() * .8), 1 + rnd() * 1.5); } }
  const o = goldCan.getContext('2d'); o.globalCompositeOperation = 'source-over'; o.clearRect(0, 0, W, H);
  setF(o, 700, size, false); o.textAlign = 'center';
  const by = base - top, gy0 = by - size * .78, g = o.createLinearGradient(0, gy0, 0, by + size * .04);
  [[0, '#fff3c4'], [.16, '#f7cf72'], [.38, '#d1922f'], [.5, '#7d5212'], [.56, '#c98d2c'], [.72, '#f2c35e'], [.88, '#b87a22'], [1, '#5e3a0b']].forEach(([k, c]) => g.addColorStop(k, c));
  o.fillStyle = g; o.fillText(text, cx, by);
  o.globalCompositeOperation = 'source-atop'; o.drawImage(brushCan, 0, 0);
  o.lineWidth = size * .018; o.strokeStyle = 'rgba(255,240,190,.75)'; o.strokeText(text, cx, by - size * .012);
  const sw = clamp((t - .9) / .9); if (sw > 0 && sw < 1) { const x = -300 + sw * (W + 600), lg = o.createLinearGradient(x - 140, 0, x + 140, H); lg.addColorStop(0, 'rgba(255,250,230,0)'); lg.addColorStop(.5, 'rgba(255,250,230,.7)'); lg.addColorStop(1, 'rgba(255,250,230,0)'); o.fillStyle = lg; o.fillRect(0, 0, W, H); }
  ctx.drawImage(goldCan, 0, top);
}
// ---- Cierre con logo (sincronizado con el rugido) ----
let logoCan = null;
S.logo = function (ctx, sc, t, ex, tl) {
  const img = tl.w.logo, A = d => ap(t, d, .5);
  ctx.fillStyle = 'rgba(4,4,6,.72)'; ctx.fillRect(0, 0, VW, VH);
  const cx = VW / 2, cy = 820, k = eo(clamp(t / .32)), sz = 640 * (1.22 - .22 * k);
  const sh = t < .9 ? Math.exp(-t * 6) : 0, dx = Math.sin(t * 95) * 16 * sh, dy = Math.cos(t * 71) * 12 * sh;
  const glow = .5 * Math.exp(-t * 1.6) + .22;
  let g = ctx.createRadialGradient(cx, cy, 0, cx, cy, 520); g.addColorStop(0, 'rgba(240,162,59,' + glow.toFixed(3) + ')'); g.addColorStop(.55, 'rgba(125,29,44,' + (glow * .5).toFixed(3) + ')'); g.addColorStop(1, 'rgba(8,9,11,0)');
  ctx.fillStyle = g; ctx.fillRect(0, 0, VW, VH);
  if (img && (img.naturalWidth || img.width)) {
    const N = 640; if (!logoCan) { logoCan = document.createElement('canvas'); logoCan.width = logoCan.height = N; }
    const o = logoCan.getContext('2d'); o.globalCompositeOperation = 'source-over'; o.clearRect(0, 0, N, N); o.drawImage(img, 0, 0, N, N);
    const sw = clamp((t - .75) / .8); if (sw > 0 && sw < 1) { o.globalCompositeOperation = 'source-atop'; const x = -N * .6 + sw * N * 2.2, lg = o.createLinearGradient(x - 120, 0, x + 120, N); lg.addColorStop(0, 'rgba(255,240,200,0)'); lg.addColorStop(.5, 'rgba(255,240,200,.32)'); lg.addColorStop(1, 'rgba(255,240,200,0)'); o.fillStyle = lg; o.fillRect(0, 0, N, N); }
    o.globalCompositeOperation = 'destination-in'; const rg = o.createRadialGradient(N / 2, N / 2, N * .36, N / 2, N / 2, N * .5); rg.addColorStop(0, 'rgba(0,0,0,1)'); rg.addColorStop(1, 'rgba(0,0,0,0)'); o.fillStyle = rg; o.fillRect(0, 0, N, N);
    ctx.save(); ctx.globalAlpha = clamp(t / .12); ctx.globalCompositeOperation = 'lighter'; ctx.drawImage(logoCan, cx - sz / 2 + dx, cy - sz / 2 + dy, sz, sz); ctx.restore();
  }
  ctx.save(); ctx.globalAlpha = A(.45); goldText(ctx, 'FNF-SEP', cx, 1300 + (1 - A(.45)) * 30, 150, t); ctx.restore(); ctx.textAlign = 'center';
  setF(ctx, 500, 28, true); ctx.fillStyle = C.amb; txt(ctx, 'LA FATIGA NO SE GESTIONA. SE DISEÑA.', cx, 1360, A(.75), 0); ctx.textAlign = 'left';
};
ICONS.clock = c => { c.beginPath(); c.arc(0, .04, .34, 0, Math.PI * 2); c.stroke(); L(c, 0, .04, 0, -.18); L(c, 0, .04, .14, .12); FR(c, -.06, -.42, .12, .06); };

function drawFrame(ctx, tl, T) {
  const sc = sceneAt(tl, T), t = T - sc.start, last = sc === tl.scenes[tl.scenes.length - 1];
  const ex = last ? 1 : 1 - eio(clamp((t - (sc.dur - .3)) / .3));
  drawBg(ctx, T, sc.kind);
  ctx.textAlign = 'left'; ctx.textBaseline = 'alphabetic'; ctx.globalAlpha = 1;
  S[sc.kind](ctx, sc, t, ex, tl, T);
  ctx.globalAlpha = 1; if (sc.kind !== 'logo') drawHud(ctx, tl, T, sc);
  return sc;
}
