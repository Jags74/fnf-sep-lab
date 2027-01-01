// FNF-SEP LAB · fichas de ejercicios: se abren al tocar un ejercicio del entreno
(function () {
  const h = s => String(s == null ? '' : s).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
  const CFG = window.LAB_CFG || {};
  const BR={Hombros:'M71 57C59 58 53 68 55 83C62 84 69 77 75 68C78 63 77 58 71 57Z',Antebrazos:'M53 118C47 128 43 142 42 157L50 159C57 148 63 133 63 115C60 119 56 120 53 118Z'},BI='M56 86C51 95 50 106 54 115C59 118 65 113 67 104C70 95 70 87 69 80C65 84 61 87 56 86Z';
  const FR={...BR,Cuello:'M92 38L91 50L99.3 55L99.3 42Z',Trapecio:'M90 47L74 56L95 57Z','Bíceps':BI,Pecho:'M99 60L79 59C75 68 71 75 74 84C81 92 93 91 99 86Z',Core:'M99 90C91 95 81 94 75 89C75 105 78 118 78 130C80 140 88 149 99 156Z','Cuádriceps':'M76 140C69 156 68 182 75 205C81 210 89 209 92 203C96 186 95 172 92 161C86 156 80 149 76 140Z',Aductores:'M94 160L99 161C99 176 98 189 94.5 198C98 184 97 172 94 160Z'};
  const BK={...BR,Cuello:'M93 38L92 46L99.3 42L99.3 37Z',Trapecio:'M99.3 45L92 49L75 57L88 66L99.3 98Z','Tríceps':BI,Espalda:'M86 68L76 70C72 84 75 104 82 119L98 103Z',Lumbares:'M99.3 107L84 122L83 136L99.3 142Z','Glúteos':'M99.3 144L82 138C73 147 72 160 78 168C86 173 96 171 99.3 164Z',Isquios:'M75 171C72 185 73 198 77 209L92 209C97 196 98 183 98 170C91 176 82 176 75 171Z',Gemelos:'M76 215C69 229 72 246 80 255C88 250 93 232 91 215Z'};
  const BASE='M100 41L91 41L90 48L72 56C58 57 52 67 54 84C49 95 48 107 52 117C46 128 42 142 41 158C37 166 38 174 43 176C49 176 51 168 51 159C58 148 64 132 65 114C68 107 70 100 71 92C73 106 76 120 76 132C67 150 66 182 74 210C68 228 70 248 78 266L74 276L89 277L90 266C94 250 95 232 93 212C98 196 99 180 99 163L100 158Z';
  const med = (M, x) => Object.entries(M).map(([k, d]) => `<path d="${d}" fill="${x.m1.includes(k) ? '#f0a23b' : x.m2.includes(k) ? '#a83246' : '#4c4a49'}"/>`).join('');
  const lado = (M, x, t) => { const g = `<path d="${BASE}" fill="#2c2b2c"/>` + med(M, x); return `<g transform="translate(${t} 0)"><ellipse cx="100" cy="23" rx="12.5" ry="16.5" fill="#3a3939"/>${g}<g transform="matrix(-1 0 0 1 200 0)">${g}</g></g>`; };
  const cuerpo = x => `<svg viewBox="34 2 262 298" role="img" aria-label="Músculos principales: ${h(x.m1.join(', '))}">${lado(FR, x, 0)}${lado(BK, x, 130)}<g fill="#aaa397" font-size="19" text-anchor="middle"><text x="100" y="294">Delante</text><text x="230" y="294">Detrás</text></g></svg>`;
  let DB = null, hoja = null, pila = [];
  const carga = () => DB ? Promise.resolve(DB) : (window.LAB_EJ ? Promise.resolve(window.LAB_EJ) : fetch(CFG.base + 'assets/ejercicios.json?v=' + CFG.v).then(r => { if (!r.ok) throw 0; return r.json(); })).then(d => (DB = { fuente: d.fuente, by: Object.fromEntries(d.ejercicios.map(x => [x.id, x])) }));
  const actual = () => { try { return JSON.parse(document.getElementById('wk').textContent).num; } catch (e) { return ''; } };
  function pinta(id) {
    const x = DB.by[id], n = actual(), otros = x.e.filter(e => e !== n), par = { dominadas: 'kipping', kipping: 'dominadas' }[id];
    const mat = x.mat.includes('Banco') && x.mat[0] === 'Barra' ? 'Barra y banco' : x.mat.join(' o ');
    hoja.innerHTML = `<div class="ejt"><div><h2 tabindex="-1">${h(x.n)}</h2><span>${h(x.p.join(' · '))}</span></div><button type="button" class="btn ghost" data-x>Cerrar</button></div>
${par && x.sv.includes(n) ? `<p class="msg">Este entreno no indica la variante. <a role="button" href="#ficha-${par}" data-ej="${par}">Ver ${h(DB.by[par].n.toLowerCase())}</a></p>` : ''}
<div class="ejc">${cuerpo(x)}<dl><dt>Principales</dt><dd class="p1">${h(x.m1.join(', '))}</dd>${x.m2.length ? `<dt>Ayudan</dt><dd class="p2">${h(x.m2.join(', '))}</dd>` : ''}<dt>Material</dt><dd>${h(mat)}</dd></dl></div>
<h3>Claves</h3><ul>${x.c.map(c => `<li>${h(c)}</li>`).join('')}</ul><h3>Error típico</h3><p>${h(x.o)}</p>
<h3>Si hay que adaptar</h3><div class="ejs">${x.a.map(a => a.id ? `<button type="button" data-ej="${a.id}">${h(DB.by[a.id].n)}</button>` : `<span>${h(a.t[0].toUpperCase() + a.t.slice(1))}</span>`).join('')}</div>
${otros.length ? `<h3>También en</h3><div class="ejs">${otros.map(e => `<a href="${h(CFG.base || '')}entreno/${e}/">${e}</a>`).join('')}</div>` : ''}
${x.mk ? `<p class="ejf">${h(DB.fuente)}</p>` : ''}${pila.length ? '<button type="button" class="btn ghost" data-atras>Volver a la ficha anterior</button>' : ''}`;
    hoja.scrollTop = 0; hoja.dataset.id = id;
  }
  async function abre(id) {
    if (!hoja) {
      hoja = document.createElement('dialog'); hoja.className = 'ejh'; hoja.setAttribute('aria-label', 'Ficha del ejercicio'); document.body.append(hoja);
      hoja.addEventListener('click', e => { if (e.target === hoja || e.target.closest('[data-x]')) hoja.close(); else if (e.target.closest('[data-atras]')) pinta(pila.pop()); });
      hoja.addEventListener('close', () => { pila = []; document.body.style.overflow = ''; });
    }
    try { await carga(); } catch (e) { hoja.innerHTML = '<p>No se ha podido cargar la ficha. Revisa la conexión.</p><button type="button" class="btn ghost" data-x>Cerrar</button>'; if (!hoja.open) hoja.showModal(); return; }
    if (!DB.by[id]) return;
    if (hoja.open) pila.push(hoja.dataset.id);
    pinta(id); if (!hoja.open) { hoja.showModal(); document.body.style.overflow = 'hidden'; }
    hoja.querySelector('h2').focus({ preventScroll: true });
  }
  document.addEventListener('click', e => { const b = e.target.closest('[data-ej]'); if (b) { e.preventDefault(); abre(b.dataset.ej); } });
  document.addEventListener('keydown', e => { if (e.key === ' ' && e.target.matches && e.target.matches('a[data-ej]')) { e.preventDefault(); e.target.click(); } });
})();
